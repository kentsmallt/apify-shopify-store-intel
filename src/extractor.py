"""Zero-browser Shopify Store & Product Pricing Intelligence Extractor."""

from __future__ import annotations

import asyncio
import datetime as dt
import re
import statistics
from collections import Counter
from typing import Any
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup

from src.ssrf_guard import ResolverFn, SSRFError, assert_safe_url, is_public_ip, safe_request

USER_AGENT = (
    "Mozilla/5.0 (compatible; ShopifyStoreIntelBot/1.0; "
    "+https://github.com/kentsmallt/apify-shopify-store-intel)"
)

APP_FINGERPRINTS: dict[str, tuple[str, ...]] = {
    "Klaviyo": ("klaviyo", "static.klaviyo.com", "_learnq"),
    "Judge.me": ("judge.me", "jdgm-widget", "cdn.judge.me"),
    "Loox": ("loox.io", "loox-reviews"),
    "Recharge": ("rechargepayments.com", "rechargeapps.com", "rc-widget"),
    "Yotpo": ("yotpo.com", "staticw2.yotpo.com"),
    "Gorgias": ("gorgias.chat", "config.gorgias.io"),
    "Okendo": ("okendo.io", "oke-reviews"),
    "Privy": ("privy.com", "widget.privy.com"),
    "Smile.io": ("smile.io", "sweettooth.io"),
    "Triple Whale": ("triplewhale", "api.config-security.com/event"),
    "Attentive": ("attn.tv", "attentivemobile"),
    "Stamped.io": ("stamped.io", "cdn1.stamped.io"),
    "Postscript": ("postscript.io", "sdk.postscript.io"),
    "Shogun": ("getshogun.com", "shogun-root"),
    "PageFly": ("pagefly.io", "__pf_"),
    "Afterpay": ("afterpay.com", "static.afterpay.com"),
    "Klarna": ("klarna.com", "js.klarna.com"),
    "Shop Pay": ("shop.app", "shopify-payment-button"),
    "Zendesk": ("zdassets.com", "zopim"),
    "Hotjar": ("static.hotjar.com", "_hjSettings"),
}


def normalize_store_url(raw_url: str) -> str:
    """Normalize a storefront URL or domain into a clean https:// base origin."""
    s = (raw_url or "").strip()
    if not s:
        return ""
    if "://" in s and not re.match(r"^https?://", s, flags=re.IGNORECASE):
        return ""
    if not re.match(r"^https?://", s, flags=re.IGNORECASE):
        s = "https://" + s
    parsed = urlparse(s)
    scheme = parsed.scheme.lower() if parsed.scheme in ("http", "https") else "https"
    netloc = parsed.netloc.lower().strip("/")
    return f"{scheme}://{netloc}" if netloc else ""


def detect_shopify_signals(html_text: str, headers: dict[str, str]) -> dict[str, Any]:
    """Detect whether a storefront runs on Shopify, plus theme name, currency, and installed apps."""
    low_html = (html_text or "").lower()
    low_headers = {k.lower(): v for k, v in (headers or {}).items()}

    is_shopify = (
        "x-shopid" in low_headers
        or "x-shopify-stage" in low_headers
        or "cdn.shopify.com" in low_html
        or "shopify.theme" in low_html
        or "shopify-features" in low_html
    )

    theme_name: str | None = None
    theme_match = re.search(
        r'Shopify\.theme\s*=\s*\{[^}]*"name"\s*:\s*"([^"]+)"',
        html_text or "",
        flags=re.IGNORECASE,
    )
    if theme_match:
        theme_name = theme_match.group(1).strip()

    currency: str | None = None
    curr_match = re.search(
        r'Shopify\.currency\s*=\s*\{[^}]*"active"\s*:\s*"([A-Z]{3})"',
        html_text or "",
    )
    if curr_match:
        currency = curr_match.group(1)
    else:
        meta_curr = re.search(r'"currency"\s*:\s*"([A-Z]{3})"', html_text or "")
        if meta_curr:
            currency = meta_curr.group(1)

    detected_apps = sorted(
        app_name
        for app_name, needles in APP_FINGERPRINTS.items()
        if any(needle in low_html for needle in needles)
    )

    store_name: str | None = None
    if html_text:
        soup = BeautifulSoup(html_text, "html.parser")
        og_site = soup.find("meta", attrs={"property": "og:site_name"})
        if og_site and og_site.get("content"):
            store_name = str(og_site["content"]).strip()
        elif soup.title and soup.title.string:
            store_name = soup.title.string.strip()

    return {
        "isShopify": is_shopify,
        "storeName": store_name,
        "currency": currency,
        "themeName": theme_name,
        "detectedApps": detected_apps,
    }


def _safe_float(val: Any) -> float | None:
    if val is None or val == "":
        return None
    try:
        f = float(val)
        return f if f >= 0.0 else None
    except (TypeError, ValueError):
        return None


def analyze_products(
    products: list[dict[str, Any]],
    sample_limit: int = 10,
) -> dict[str, Any]:
    """Compute pricing stats, discount %, inventory ratios, top facets, and sample products."""
    prices: list[float] = []
    discount_pcts: list[float] = []
    total_variants = 0
    in_stock_variants = 0
    in_stock_products = 0

    vendors: Counter[str] = Counter()
    product_types: Counter[str] = Counter()
    tags_counter: Counter[str] = Counter()
    sample_products: list[dict[str, Any]] = []

    for prod in products:
        if not isinstance(prod, dict):
            continue
        vendor = str(prod.get("vendor") or "").strip()
        if vendor:
            vendors[vendor] += 1
        ptype = str(prod.get("product_type") or "").strip()
        if ptype:
            product_types[ptype] += 1

        raw_tags = prod.get("tags")
        if isinstance(raw_tags, list):
            for t in raw_tags:
                ts = str(t).strip()
                if ts:
                    tags_counter[ts] += 1
        elif isinstance(raw_tags, str) and raw_tags.strip():
            for t in raw_tags.split(","):
                ts = t.strip()
                if ts:
                    tags_counter[ts] += 1

        variants = prod.get("variants") or []
        prod_prices: list[float] = []
        prod_discounts: list[float] = []
        prod_available = False

        for v in variants:
            if not isinstance(v, dict):
                continue
            total_variants += 1
            avail = bool(v.get("available", True))
            if avail:
                in_stock_variants += 1
                prod_available = True
            p = _safe_float(v.get("price"))
            if p is not None and p > 0:
                prices.append(p)
                prod_prices.append(p)
            cmp_p = _safe_float(v.get("compare_at_price"))
            if p is not None and cmp_p is not None and cmp_p > p > 0:
                disc = ((cmp_p - p) / cmp_p) * 100.0
                discount_pcts.append(disc)
                prod_discounts.append(disc)

        if prod_available:
            in_stock_products += 1

        if len(sample_products) < sample_limit:
            sample_products.append({
                "id": prod.get("id"),
                "title": prod.get("title"),
                "handle": prod.get("handle"),
                "vendor": vendor or None,
                "productType": ptype or None,
                "minPrice": round(min(prod_prices), 2) if prod_prices else None,
                "maxPrice": round(max(prod_prices), 2) if prod_prices else None,
                "avgDiscountPct": round(statistics.mean(prod_discounts), 1) if prod_discounts else 0.0,
                "inStock": prod_available,
                "variantCount": len(variants),
            })

    n_prods = len(products)
    out_of_stock_products = max(0, n_prods - in_stock_products)
    in_stock_ratio = round(in_stock_products / n_prods, 4) if n_prods > 0 else None
    variant_in_stock_ratio = round(in_stock_variants / total_variants, 4) if total_variants > 0 else None

    price_stats = {
        "minPrice": round(min(prices), 2) if prices else None,
        "medianPrice": round(statistics.median(prices), 2) if prices else None,
        "meanPrice": round(statistics.mean(prices), 2) if prices else None,
        "maxPrice": round(max(prices), 2) if prices else None,
        "discountedVariantCount": len(discount_pcts),
        "avgDiscountPct": round(statistics.mean(discount_pcts), 2) if discount_pcts else 0.0,
    }
    inventory_stats = {
        "productsAnalyzed": n_prods,
        "inStockProducts": in_stock_products,
        "outOfStockProducts": out_of_stock_products,
        "inStockProductRatio": in_stock_ratio,
        "totalVariants": total_variants,
        "inStockVariants": in_stock_variants,
        "inStockVariantRatio": variant_in_stock_ratio,
    }

    return {
        "productCountFetched": n_prods,
        "priceStats": price_stats,
        "inventoryStats": inventory_stats,
        "topVendors": [{"name": k, "count": v} for k, v in vendors.most_common(10)],
        "topProductTypes": [{"name": k, "count": v} for k, v in product_types.most_common(10)],
        "topTags": [{"name": k, "count": v} for k, v in tags_counter.most_common(15)],
        "sampleProducts": sample_products,
    }


async def _fetch_json_safe(
    client: httpx.AsyncClient,
    url: str,
    *,
    resolver: ResolverFn | None = None,
) -> dict[str, Any] | None:
    try:
        resp = await safe_request(client, "GET", url, resolver=resolver)
        if resp.status_code == 200 and "json" in (resp.headers.get("content-type") or "").lower():
            data = resp.json()
            return data if isinstance(data, dict) else None
    except Exception:
        return None
    return None


async def extract_store(
    raw_url: str,
    client: httpx.AsyncClient,
    *,
    product_limit: int = 250,
    max_products_sample: int = 10,
    resolver: ResolverFn | None = None,
) -> dict[str, Any]:
    """Extract Shopify intelligence for a single storefront URL."""
    now_iso = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    base_url = normalize_store_url(raw_url)
    domain = urlparse(base_url).netloc if base_url else ""

    if not base_url:
        return {
            "url": raw_url,
            "finalUrl": None,
            "domain": "",
            "status": "error",
            "isShopify": False,
            "charged": False,
            "error": "Invalid or empty URL",
            "extractedAt": now_iso,
        }

    try:
        home_resp = await safe_request(client, "GET", base_url, resolver=resolver)
    except Exception as exc:
        return {
            "url": raw_url,
            "finalUrl": None,
            "domain": domain,
            "status": "error",
            "isShopify": False,
            "charged": False,
            "error": f"Request failed: {exc.__class__.__name__}: {exc}",
            "extractedAt": now_iso,
        }

    final_origin = normalize_store_url(str(home_resp.url)) or base_url
    final_domain = urlparse(final_origin).netloc or domain

    if home_resp.status_code in (429, 503):
        return {
            "url": raw_url,
            "finalUrl": str(home_resp.url),
            "domain": final_domain,
            "status": "rate_limited",
            "httpStatus": home_resp.status_code,
            "isShopify": False,
            "charged": False,
            "error": f"Storefront rate-limited or unavailable (HTTP {home_resp.status_code})",
            "extractedAt": now_iso,
        }

    if home_resp.status_code >= 400:
        return {
            "url": raw_url,
            "finalUrl": str(home_resp.url),
            "domain": final_domain,
            "status": "error",
            "httpStatus": home_resp.status_code,
            "isShopify": False,
            "charged": False,
            "error": f"HTTP {home_resp.status_code}",
            "extractedAt": now_iso,
        }

    signals = detect_shopify_signals(home_resp.text, dict(home_resp.headers))

    # Concurrently probe public Shopify JSON endpoints
    prod_json, coll_json, meta_json = await asyncio.gather(
        _fetch_json_safe(client, f"{final_origin}/products.json?limit={int(product_limit)}", resolver=resolver),
        _fetch_json_safe(client, f"{final_origin}/collections.json?limit=50", resolver=resolver),
        _fetch_json_safe(client, f"{final_origin}/meta.json", resolver=resolver),
    )

    products = prod_json.get("products", []) if isinstance(prod_json, dict) else []
    collections = coll_json.get("collections", []) if isinstance(coll_json, dict) else []

    is_shopify = bool(signals["isShopify"] or products or collections or (meta_json and "myshopify_domain" in meta_json))
    store_name = (meta_json.get("name") if isinstance(meta_json, dict) else None) or signals["storeName"]
    currency = (meta_json.get("currency") if isinstance(meta_json, dict) else None) or signals["currency"]

    catalog = analyze_products(products if isinstance(products, list) else [], sample_limit=max_products_sample)

    return {
        "url": raw_url,
        "finalUrl": str(home_resp.url),
        "domain": final_domain,
        "status": "ok",
        "httpStatus": home_resp.status_code,
        "isShopify": is_shopify,
        "charged": True,
        "storeName": store_name,
        "myshopifyDomain": meta_json.get("myshopify_domain") if isinstance(meta_json, dict) else None,
        "currency": currency,
        "themeName": signals["themeName"],
        "detectedApps": signals["detectedApps"],
        "collectionCountFetched": len(collections) if isinstance(collections, list) else 0,
        "collections": [
            {"title": c.get("title"), "handle": c.get("handle"), "productsCount": c.get("products_count")}
            for c in (collections[:15] if isinstance(collections, list) else [])
            if isinstance(c, dict)
        ],
        **catalog,
        "error": None,
        "extractedAt": now_iso,
    }


async def extract_batch(
    urls: list[str],
    *,
    product_limit: int = 250,
    max_products_sample: int = 10,
    max_concurrency: int = 5,
    timeout_seconds: float = 12.0,
    resolver: ResolverFn | None = None,
) -> list[dict[str, Any]]:
    """Concurrently extract Shopify intelligence across a batch of storefront URLs."""
    sem = asyncio.Semaphore(max(1, int(max_concurrency)))
    timeout = httpx.Timeout(timeout_seconds, connect=min(timeout_seconds, 8.0))
    headers = {"User-Agent": USER_AGENT, "Accept": "text/html,application/json;q=0.9,*/*;q=0.8"}

    async with httpx.AsyncClient(headers=headers, timeout=timeout, follow_redirects=False) as client:
        async def _worker(u: str) -> dict[str, Any]:
            async with sem:
                return await extract_store(
                    u,
                    client,
                    product_limit=product_limit,
                    max_products_sample=max_products_sample,
                    resolver=resolver,
                )

        return list(await asyncio.gather(*(_worker(u) for u in urls)))

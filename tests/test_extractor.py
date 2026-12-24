"""Unit tests for Shopify Store & Product Pricing Intelligence Extractor."""

from __future__ import annotations

import asyncio
import httpx

from src.extractor import (
    analyze_products,
    detect_shopify_signals,
    extract_store,
    normalize_store_url,
)


def test_normalize_store_url() -> None:
    assert normalize_store_url("allbirds.com/collections/all") == "https://allbirds.com"
    assert normalize_store_url("HTTPS://ExampleStore.COM/products") == "https://examplestore.com"
    assert normalize_store_url("") == ""


def test_detect_shopify_signals_theme_currency_apps() -> None:
    html = """
    <html>
      <head>
        <title>Demo Brand</title>
        <meta property="og:site_name" content="Demo Brand Co" />
        <script src="https://cdn.shopify.com/s/files/theme.js"></script>
        <script src="https://static.klaviyo.com/onsite/js/klaviyo.js"></script>
        <script src="https://cdn.judge.me/loader.js"></script>
        <script src="https://staticw2.yotpo.com/widget.js"></script>
        <script>
          Shopify.theme = {"name": "Dawn 15.0", "id": 123};
          Shopify.currency = {"active": "USD", "rate": "1.0"};
        </script>
      </head>
      <body><div class="rc-widget">Recharge</div></body>
    </html>
    """
    sig = detect_shopify_signals(html, {"x-shopid": "99999"})
    assert sig["isShopify"] is True
    assert sig["storeName"] == "Demo Brand Co"
    assert sig["currency"] == "USD"
    assert sig["themeName"] == "Dawn 15.0"
    for expected in ("Klaviyo", "Judge.me", "Yotpo", "Recharge"):
        assert expected in sig["detectedApps"]


def test_analyze_products_pricing_discounts_and_inventory() -> None:
    products = [
        {
            "id": 1,
            "title": "Merino Runner",
            "handle": "merino-runner",
            "vendor": "Allbirds",
            "product_type": "Shoes",
            "tags": ["wool", "running"],
            "variants": [
                {"price": "80.00", "compare_at_price": "100.00", "available": True},
                {"price": "100.00", "compare_at_price": None, "available": False},
            ],
        },
        {
            "id": 2,
            "title": "Tree Dasher",
            "handle": "tree-dasher",
            "vendor": "Allbirds",
            "product_type": "Shoes",
            "tags": "running, eco",
            "variants": [
                {"price": "120.00", "compare_at_price": "150.00", "available": False},
            ],
        },
    ]
    out = analyze_products(products, sample_limit=5)
    assert out["productCountFetched"] == 2
    assert out["priceStats"]["minPrice"] == 80.0
    assert out["priceStats"]["medianPrice"] == 100.0
    assert out["priceStats"]["maxPrice"] == 120.0
    assert out["priceStats"]["discountedVariantCount"] == 2
    assert out["priceStats"]["avgDiscountPct"] == 20.0
    assert out["inventoryStats"]["inStockProducts"] == 1
    assert out["inventoryStats"]["outOfStockProducts"] == 1
    assert out["inventoryStats"]["inStockProductRatio"] == 0.5
    assert out["topVendors"][0] == {"name": "Allbirds", "count": 2}
    assert out["topTags"][0] == {"name": "running", "count": 2}
    assert len(out["sampleProducts"]) == 2


def test_extract_store_mocked_shopify_and_rate_limit() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.host == "rate-limited.example":
            return httpx.Response(429, text="Too Many Requests")
        if request.url.path == "/products.json":
            return httpx.Response(200, json={"products": [{"id": 10, "title": "Mug", "handle": "mug", "vendor": "V1", "product_type": "Home", "tags": ["ceramic"], "variants": [{"price": "25.00", "compare_at_price": "50.00", "available": True}]}]})
        if request.url.path == "/collections.json":
            return httpx.Response(200, json={"collections": [{"title": "Best Sellers", "handle": "best", "products_count": 12}]})
        if request.url.path == "/meta.json":
            return httpx.Response(200, json={"name": "Mock Shop", "currency": "EUR", "myshopify_domain": "mock-shop.myshopify.com"})
        return httpx.Response(200, headers={"x-shopid": "123"}, text='<script>Shopify.theme={"name":"Impulse"};</script><script src="https://config.gorgias.io/chat.js"></script>')

    async def _run() -> None:
        transport = httpx.MockTransport(handler)
        async def _pub_resolver(_host: str) -> list[str]:
            return ["93.184.216.34"]

        async with httpx.AsyncClient(transport=transport) as client:
            ok_res = await extract_store("https://mock-shop.example", client, resolver=_pub_resolver)
            assert ok_res["status"] == "ok"
            assert ok_res["isShopify"] is True
            assert ok_res["charged"] is True
            assert ok_res["storeName"] == "Mock Shop"
            assert ok_res["currency"] == "EUR"
            assert ok_res["themeName"] == "Impulse"
            assert "Gorgias" in ok_res["detectedApps"]
            assert ok_res["priceStats"]["avgDiscountPct"] == 50.0
            assert ok_res["collectionCountFetched"] == 1

            rl_res = await extract_store("https://rate-limited.example", client, resolver=_pub_resolver)
            assert rl_res["status"] == "rate_limited"
            assert rl_res["charged"] is False

    asyncio.run(_run())


def test_extract_store_non_shopify_graceful() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path in ("/products.json", "/collections.json", "/meta.json"):
            return httpx.Response(404, text="Not Found")
        return httpx.Response(200, text="<html><head><title>Plain Blog</title></head><body>Hello</body></html>")

    async def _run() -> None:
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            async def _pub(_h: str) -> list[str]:
                return ["93.184.216.34"]

            res = await extract_store("https://plain-blog.example", client, resolver=_pub)
            assert res["status"] == "ok"
            assert res["isShopify"] is False
            assert res["storeName"] == "Plain Blog"
            assert res["productCountFetched"] == 0
            assert res["priceStats"]["minPrice"] is None

    asyncio.run(_run())


def test_extract_store_invalid_url_not_charged() -> None:
    async def _run() -> None:
        async with httpx.AsyncClient() as client:
            res = await extract_store("", client)
            assert res["status"] == "error"
            assert res["charged"] is False

    asyncio.run(_run())


def test_ssrf_guard_blocks_internal_metadata_cgnat_ipv6_and_schemes() -> None:
    import asyncio
    from src.ssrf_guard import is_public_ip

    assert is_public_ip("93.184.216.34") is True
    assert is_public_ip("127.0.0.1") is False
    assert is_public_ip("10.0.0.1") is False
    assert is_public_ip("169.254.169.254") is False
    assert is_public_ip("100.64.0.1") is False
    assert is_public_ip("::ffff:127.0.0.1") is False
    assert is_public_ip("::ffff:169.254.169.254") is False

    blocked_urls = [
        "http://127.0.0.1",
        "http://localhost",
        "http://169.254.169.254/latest/meta-data/",
        "http://10.0.0.1",
        "http://100.64.0.1",
        "http://[::ffff:127.0.0.1]/",
        "file:///etc/passwd",
        "http://user:pass@shop.example/",
    ]
    called: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        called.append(str(request.url))
        if request.url.host == "redir.example":
            return httpx.Response(302, headers={"location": "http://169.254.169.254/latest/meta-data/"})
        if request.url.path.endswith(".json"):
            return httpx.Response(404, text="not found")
        return httpx.Response(200, text="<html><title>Public Store</title></html>")

    async def _pub(_host: str) -> list[str]:
        return ["93.184.216.34"]

    async def _priv(_host: str) -> list[str]:
        return ["100.64.0.1"]

    async def _run() -> None:
        transport = httpx.MockTransport(handler)
        async with httpx.AsyncClient(transport=transport) as client:
            for u in blocked_urls:
                res = await extract_store(u, client)
                assert res["status"] == "error", f"expected error for {u}: {res}"
                assert res["charged"] is False
            assert called == [], f"blocked URLs hit transport: {called}"

            res_priv = await extract_store("https://cgnat-rebind.example", client, resolver=_priv)
            assert res_priv["status"] == "error" and res_priv["charged"] is False
            assert called == []

            res_redir = await extract_store("https://redir.example", client, resolver=_pub)
            assert res_redir["status"] == "error" and res_redir["charged"] is False
            assert "169.254.169.254" not in " ".join(called)

            res_ok = await extract_store("https://public-store.example", client, resolver=_pub)
            assert res_ok["status"] == "ok" and res_ok["charged"] is True

    asyncio.run(_run())

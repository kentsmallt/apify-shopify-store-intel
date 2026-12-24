# Shopify Store & Product Pricing Intelligence Extractor

> **When to call this Actor (AI Agent Trigger):** Call `0xnut6/apify-shopify-store-intel` whenever an e-commerce analyst, GTM agent, or pricing monitor needs structured Shopify storefront intelligence—product catalog sample, price distribution, discount depth, currency, apps/tech signals, and social links—without launching a headless browser.

Zero-browser, high-speed Apify Actor for **e-commerce researchers, DTC agencies, SaaS GTM teams, and AI agents**. Extract structured Shopify store metadata, pricing distribution, discount depth, stockout ratios, top vendors/product types/tags, detected Shopify theme, installed marketing/review/subscription apps, and a clean product sample—all in **256 MB RAM** at **$1.00 / 1,000 stores** (Pay-Per-Event: `extract-store`).

## What You Get Per Storefront
- **Store Identity**: `isShopify`, `storeName`, `myshopifyDomain`, `currency`, `themeName`
- **App Stack Fingerprinting**: Detects Klaviyo, Judge.me, Loox, Recharge, Yotpo, Gorgias, Okendo, Privy, Smile.io, Triple Whale, Attentive, Stamped.io, Postscript, Shogun, PageFly, Afterpay, Klarna, Shop Pay, Zendesk, Hotjar
- **Pricing & Promotion Stats**: `minPrice`, `medianPrice`, `meanPrice`, `maxPrice`, `discountedVariantCount`, `avgDiscountPct`
- **Inventory Health**: `inStockProducts`, `outOfStockProducts`, `inStockProductRatio`, `totalVariants`, `inStockVariantRatio`
- **Catalog Taxonomy**: `topVendors`, `topProductTypes`, `topTags`, `collections`, and `sampleProducts`

## Pay-Per-Event Pricing
- **Event**: `extract-store` — **$0.001 / store ($1.00 per 1,000 stores)**
- Unreachable, invalid, or HTTP 429/503 rate-limited stores are **never charged ($0)**.
- **Up to 250× Cheaper Than Browser Scrapers**: Zero start fee and **$0.001/store** vs. typical Shopify browser actors charging **$0.25 start + $0.03/result** (5,000 stores on Apify's $5 free credit).
- **Direct MCP Endpoint (Streamable HTTP)**: `https://mcp.apify.com?tools=0xnut6/apify-shopify-store-intel`

## Quick Start (Local)
```bash
pip install -r requirements.txt
python3 -m src https://www.allbirds.com
pytest -v
```

<!-- growth-wave1-cro -->
## Example Input & Output (Shopify Store & Pricing Intelligence)

Use this Actor as a **Shopify store analyzer**, a **Shopify competitor price tracker**, a **Shopify app detector** (Klaviyo, Judge.me, Loox, Recharge...), a **Shopify theme detector**, or a **product catalog and stockout analyzer**.

**Input**:

```json
{
  "urls": ["https://www.allbirds.com", "https://www.gymshark.com"],
  "maxProductsSample": 10,
  "productLimit": 250
}
```

**Run it from the REST API**:

```bash
curl -X POST "https://api.apify.com/v2/acts/0xnut6~apify-shopify-store-intel/run-sync-get-dataset-items?token=$APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"urls": ["https://www.allbirds.com"]}'
```

**Example output row** (real run on `https://www.allbirds.com`; arrays shortened with `...`):

```json
{
  "url": "https://www.allbirds.com",
  "finalUrl": "https://www.allbirds.com",
  "domain": "www.allbirds.com",
  "status": "ok",
  "httpStatus": 200,
  "isShopify": true,
  "charged": true,
  "storeName": "Allbirds",
  "myshopifyDomain": "weareallbirds.myshopify.com",
  "currency": "USD",
  "themeName": "[DNAM Theme July 2026]",
  "detectedApps": [
    "Attentive",
    "Shop Pay",
    "... 1 more"
  ],
  "collectionCountFetched": 50,
  "collections": [
    {
      "title": "$109 Tree Dashers for Outlet Discount Code",
      "handle": "109-tree-dashers-for-outlet-discount-code",
      "productsCount": 0
    },
    {
      "title": "30% Off Tree Runner Go & Tree Gliders",
      "handle": "30-off-tree-runner-go-tree-gliders",
      "productsCount": 107
    },
    "... 13 more"
  ],
  "productCountFetched": 250,
  "priceStats": {
    "minPrice": 14.0,
    "medianPrice": 87.5,
    "meanPrice": 86.76,
    "maxPrice": 500.0,
    "discountedVariantCount": 1560,
    "avgDiscountPct": 30.66
  },
  "inventoryStats": {
    "productsAnalyzed": 250,
    "inStockProducts": 249,
    "outOfStockProducts": 1,
    "inStockProductRatio": 0.996,
    "totalVariants": 2695,
    "inStockVariants": 1617,
    "inStockVariantRatio": 0.6
  },
  "topVendors": [
    {
      "name": "Allbirds",
      "count": 250
    }
  ],
  "topProductTypes": [
    {
      "name": "Shoes",
      "count": 191
    },
    {
      "name": "Apparel",
      "count": 41
    },
    "... 3 more"
  ],
  "topTags": [
    {
      "name": "allbirds::complete => true",
      "count": 213
    },
    {
      "name": "shoes",
      "count": 192
    },
    "... 13 more"
  ],
  "sampleProducts": [
    {
      "id": 7215691726928,
      "title": "Men's Wool Cruiser - Soft Eucalyptus (Burnt Olive Sole)",
      "handle": "mens-wool-cruiser-soft-eucalyptus-burnt-olive-sole",
      "vendor": "Allbirds",
      "productType": "Shoes",
      "minPrice": 84.0,
      "maxPrice": 84.0,
      "avgDiscountPct": 30.0,
      "inStock": true,
      "variantCount": 13
    },
    {
      "id": 7215641886800,
      "title": "Women's Wool Cruiser Slip On - Shadow Blue (Natural White Sole)",
      "handle": "womens-wool-cruiser-slip-on-shadow-blue-natural-white-sole",
      "vendor": "Allbirds",
      "productType": null,
      "minPrice": 110.0,
      "maxPrice": 110.0,
      "avgDiscountPct": 0.0,
      "inStock": true,
      "variantCount": 13
    },
    "... 8 more"
  ],
  "error": null,
  "extractedAt": "2026-12-24T18:30:51Z"
}
```

**How to read the output**

| Field | Meaning |
|---|---|
| `isShopify` | Whether the storefront looks like Shopify |
| `storeName`, `myshopifyDomain`, `currency`, `themeName` | Store identity and theme |
| `detectedApps[]` | Marketing, review, subscription and payment apps fingerprinted on the storefront |
| `priceStats` | `minPrice`, `medianPrice`, `meanPrice`, `maxPrice`, `discountedVariantCount`, `avgDiscountPct` |
| `inventoryStats` | In-stock vs out-of-stock products and variants, with ratios |
| `topVendors`, `topProductTypes`, `topTags`, `collections` | Catalog taxonomy |
| `sampleProducts[]` | Product sample with price range, discount and stock flag |
| `charged` | `false` for unreachable, invalid or rate-limited stores, which are not billed |

**Related tools**
- Competitor positioning and pricing battlecards from landing pages: [RivalBrief (free web app)](https://kentsmallt.github.io/rivalbrief/)
- Tech stack, pricing page and contact links for any website: [Website Tech & Contact Extractor](https://apify.com/0xnut6/apify-website-tech-contact-extractor)

## License
MIT

## Claude Desktop & Cursor MCP Integration (`actors-mcp-server`)

Connect Apify's official MCP server in **Claude Desktop** or **Cursor** (`mcp.json`):

```json
{
  "mcpServers": {
    "apify": {
      "command": "npx",
      "args": ["-y", "@apify/actors-mcp-server", "--actors", "0xnut6/apify-shopify-store-intel"],
      "env": { "APIFY_TOKEN": "<YOUR_APIFY_TOKEN>" }
    }
  }
}
```

Then invoke tool `0xnut6/apify-shopify-store-intel` with JSON input:

```json
{ "urls": ["https://www.allbirds.com"], "maxProductsSample": 50, "maxConcurrency": 5, "timeoutSeconds": 15 }
```

## Edge Cases, Timeouts & Rate-Limit Behavior

- **Non-Shopify or password-protected stores**: If `/products.json` is disabled, password-gated, or returns HTTP 403/404, the Actor returns a structured partial record with explicit status flags instead of failing the run.
- **Catalog size bounds**: Controlled via `maxProductsSample` / `productLimit` to keep runtime fast and memory within 256 MB on large catalogs.
- **Rate-limit & timeout handling**: Respects `maxConcurrency` and `timeoutSeconds`; keep `maxConcurrency <= 5` when auditing multiple stores behind Shopify CDN / Cloudflare to avoid 429 responses.

# Shopify Scraper — Products, Prices, Discounts, Inventory & App Stack ($1 / 1K)

Extract structured Shopify storefront intelligence — product pricing distribution, discount depth, stockout ratios, theme name, and installed e-commerce apps — at **$0.001 per store ($1.00 per 1,000 stores)** with **zero headless browser, zero proxies, and $0 charged on failed or rate-limited stores**.

Compared to $79–$250/month e-commerce competitor spy SaaS subscriptions, this Pay-Per-Event Actor cuts unit intelligence cost by up to **250×** while delivering clean JSON and CSV ready for pricing dashboards, AI agents, and agency lead qualification.

---

## For AI Agents & MCP Clients

- **Hosted MCP Endpoint (Claude, Cursor, Windsurf, LangChain, n8n):**
  ```text
  https://mcp.apify.com?tools=0xnut6/apify-shopify-store-intel
  ```
- **Apify Store Page:** [apify.com/0xnut6/apify-shopify-store-intel](https://apify.com/0xnut6/apify-shopify-store-intel)
- **Pay-Per-Event Pricing:** **$0.0010 / `extract-store` ($1.00 / 1,000 stores)** (Apify's $5/mo free tier covers 5,000–10,000 calls at $0 out of pocket; $0 charged on failed inputs).
- **1-Click Free n8n Workflow Template:** [kentsmallt.github.io/apify-n8n-templates](https://kentsmallt.github.io/apify-n8n-templates/) (`02-shopify-store-intel-n8n.json`).
- **Quick JSON Input Example:**
  ```json
  {
  "storeUrls": ["https://gymshark.com"]
}
  ```

---


## What You Get Per Storefront

- **Pricing & Discount Analytics:** Min, median, mean, and max prices across up to 250 sampled products, average discount percentage (`avgDiscountPct`), and count of discounted variants.
- **Inventory & Stockout Health:** Exact `inStockProducts`, `outOfStockProducts`, `inStockProductRatio`, and `inStockVariantRatio` to spot fast-moving SKUs or supply-chain gaps.
- **Installed App Stack Detection:** Fingerprints 15+ high-signal Shopify apps including **Klaviyo, Loox, Recharge, Yotpo, Gorgias, Okendo, Privy, Attentive, Postscript, Shogun, PageFly, Afterpay, Klarna, Zendesk, and Hotjar**.
- **Catalog & Theme Metadata:** Store name, `myshopifyDomain`, currency, active `themeName`, top vendors, top product types, top tags, collections, and sample products.
- **Zero-Failure Billing + SSRF Guard:** Non-200 responses, HTTP 429/503 rate limits, invalid URLs, and private-IP redirects return `"charged": false` at $0 cost.

---

## Input Configuration

Pass `urls` (storefront domains or full URLs), `productLimit` (products fetched from `/products.json`, default `250`), `maxProductsSample` (sample rows kept in output, default `10`), `maxConcurrency` (default `5`), and `timeoutSeconds` (default `12`):

```json
{
  "urls": [
    "https://allbirds.com",
    "https://gymshark.com"
  ],
  "productLimit": 100,
  "maxProductsSample": 5,
  "maxConcurrency": 5,
  "timeoutSeconds": 12
}
```

---

## Real Output Examples (JSON & CSV)

### JSON Dataset Item (Exact Schema)

```json
{
  "url": "https://allbirds.com",
  "finalUrl": "https://www.allbirds.com/",
  "domain": "www.allbirds.com",
  "status": "ok",
  "httpStatus": 200,
  "isShopify": true,
  "charged": true,
  "storeName": "Allbirds",
  "myshopifyDomain": "allbirds.myshopify.com",
  "currency": "USD",
  "themeName": "Allbirds Production",
  "detectedApps": ["Klaviyo", "Yotpo", "Afterpay", "Gorgias"],
  "collectionCountFetched": 50,
  "collections": [
    { "title": "Men's Runners", "handle": "mens-runners", "productsCount": 24 }
  ],
  "productCountFetched": 100,
  "priceStats": {
    "minPrice": 18.0,
    "medianPrice": 110.0,
    "meanPrice": 104.35,
    "maxPrice": 175.0,
    "avgDiscountPct": 12.4,
    "discountedVariantCount": 38
  },
  "inventoryStats": {
    "productsAnalyzed": 100,
    "inStockProducts": 94,
    "outOfStockProducts": 6,
    "inStockProductRatio": 0.94,
    "totalVariants": 640,
    "inStockVariants": 552,
    "inStockVariantRatio": 0.8625
  },
  "topVendors": [{ "name": "Allbirds", "count": 100 }],
  "topProductTypes": [{ "name": "Shoes", "count": 72 }],
  "topTags": [{ "name": "wool", "count": 41 }],
  "sampleProducts": [
    {
      "id": 7123456789,
      "title": "Tree Runner",
      "handle": "mens-tree-runners",
      "vendor": "Allbirds",
      "productType": "Shoes",
      "minPrice": 98.0,
      "maxPrice": 98.0,
      "avgDiscountPct": 0.0,
      "inStock": true,
      "variantCount": 8
    }
  ],
  "error": null,
  "extractedAt": "2026-12-25T03:30:00+00:00"
}
```

### CSV Export Preview (Flattened Key Columns)

```csv
domain,status,isShopify,charged,storeName,currency,productCountFetched,priceStats/medianPrice,priceStats/avgDiscountPct,inventoryStats/inStockProductRatio,detectedApps/0,detectedApps/1
www.allbirds.com,ok,true,true,Allbirds,USD,100,110.0,12.4,0.94,Klaviyo,Yotpo
us.checkout.gymshark.com,ok,true,true,Gymshark,USD,100,46.0,18.2,0.89,Klaviyo,Klarna
```

---

## Cost Comparison: 1,000 Shopify Store Audits

| Solution | Pricing Model | Cost per 1,000 Stores | Monthly Minimum | Notes |
| :--- | :--- | ---: | ---: | :--- |
| **This Actor (Apify Free Tier)** | Pay-Per-Event (`extract-store`) | **$1.00** | **$0 / mo** | $5 free monthly credit covers **5,000 stores/mo** |
| **This Actor (Bronze / Silver / Gold)** | Tiered Pay-Per-Event | **$0.90 / $0.80 / $0.70** | **$0 / mo** | Automatic volume discount on paid Apify plans |
| Shopify Spy & E-Com Intel SaaS | Monthly seat subscription | **$79.00 – $250.00** | **$79 – $250 / mo** | Up to **250× higher** entry cost for agencies |
| Headless Browser Store Scrapers | $0.25 start + $0.03/store | **$30.25** | Variable | High RAM + Cloudflare blocks + proxy fees |

---

## Use With AI Agents (Apify MCP) & n8n

### Claude Desktop / Cursor / Windsurf (Apify Hosted MCP)

```json
{
  "mcpServers": {
    "apify-shopify-store-intel": {
      "url": "https://mcp.apify.com?tools=0xnut6/apify-shopify-store-intel",
      "headers": {
        "Authorization": "Bearer ${APIFY_TOKEN}"
      }
    }
  }
}
```

### n8n Weekly Competitor Price-Drop Monitor

1. **Schedule Trigger:** Every Monday 08:00.
2. **HTTP Request Node:** `POST https://api.apify.com/v2/acts/0xnut6~apify-shopify-store-intel/run-sync-get-dataset-items` with header `Authorization: Bearer {{ $env.APIFY_TOKEN }}` and body `{ "urls": ["https://competitor1.com", "https://competitor2.com"], "productLimit": 100 }`.
3. **IF / Slack Node:** Alert your growth channel whenever `priceStats.avgDiscountPct` increases by >5% or `inventoryStats.inStockProductRatio` drops below `0.80`.

---

## Buyer FAQ

1. **Does this work on custom-domain Shopify stores (not just `.myshopify.com`)?**
   Yes. It inspects storefront HTML signals plus public `/products.json`, `/collections.json`, and `/meta.json` endpoints on any custom domain.
2. **What if a store blocks `/products.json` or returns HTTP 429/503?**
   Rate-limited or unreachable stores return `"status": "rate_limited"` or `"error"` with `"charged": false`, so you pay $0.
3. **Do I need residential proxies?**
   No. Lightweight HTTP requests run in 256 MB RAM without proxy surcharges.
4. **Is scraping public Shopify storefront metadata legal?**
   This Actor reads only publicly accessible storefront HTML and unauthenticated catalog JSON — never behind logins, never customer PII. Always respect each site's terms and reasonable concurrency.
5. **Can I export directly to Google Sheets or Excel?**
   Yes. Apify Datasets export one-click to **CSV, Excel (.xlsx), JSON, and XML**, or pipe directly into n8n, Make, and Zapier.

---

## Related Zero-Browser Actors by 0xnut6

Pair this Actor with the rest of our Pay-Per-Event data & security stack (all 256 MB RAM, zero proxies required, $0 on failures):

| Actor | Free-Tier Rate | Best For |
| :--- | ---: | :--- |
| [Bulk Email MX, SPF & DMARC Verifier](https://apify.com/0xnut6/apify-email-mx-verifier) | **$0.50 / 1,000** | DNS-layer syntax, MX, SPF/DMARC, disposable & typo verification |
| [Website Tech Stack & Contact Extractor](https://apify.com/0xnut6/apify-website-tech-contact-extractor) | **$1.00 / 1,000** | 21+ tech fingerprints, commercial links, socials & public contact emails |
| [AI Search & GEO Readiness Auditor](https://apify.com/0xnut6/apify-ai-readiness-geo-auditor) | **$0.50 / 1,000** | 0-100 AI-readiness score, llms.txt, AI bot rules & prompt-injection flags |
| [MCP Config Security Auditor](https://apify.com/0xnut6/apify-mcp-security-auditor) | **$1.00 / 1,000** | Static security & prompt-injection scanner for mcp.json and AI tool configs |

Running a DTC brand or CRO agency? Pair this Actor with our offline [E-Commerce Profit & CRO Command Kit](https://nutty230.gumroad.com/l/ecommerce-profit-cro-kit?utm_source=github&utm_medium=readme) or browse all toolkits at [nutty230.gumroad.com](https://nutty230.gumroad.com/?utm_source=github&utm_medium=readme).

---
**Built by Kent (@0xnut6)** · Run this Actor: [apify.com/0xnut6/apify-shopify-store-intel](https://apify.com/0xnut6/apify-shopify-store-intel?utm_source=github&utm_medium=readme) · Free ready-to-import n8n workflow for this Actor: [`workflows/02-shopify-store-intel-n8n.json`](https://github.com/kentsmallt/apify-n8n-templates/blob/main/workflows/02-shopify-store-intel-n8n.json) · [GitHub `kentsmallt`](https://github.com/kentsmallt) · [X `@0xnut6`](https://x.com/0xnut6)

---

## Want a Complete Shopify Profit & 3-Competitor Pricing Audit in 48 Hours?

Skip setup and get a human-verified deliverable: **[MarginLumen Shopify True Net Margin + 3-Competitor Pricing Snapshot ($149 USD, 48h turnaround)](https://marginlumen.com/services/)** — SKU-level true net margin model, 3-competitor price & promo CSV benchmark, and prioritized profit-leak fixes. Need an automated n8n price monitor wired up? **[Fixed-price n8n Setup ($79 USD, 24h)](https://marginlumen.com/services/)**.

---

## Built by Kent (@0xnut6) — Official Links & Trust Verification

- **Flagship AI-Agent & Merchant Platform:** [marginlumen.com](https://marginlumen.com/) · [Fixed-Price Services ($79/$99/$149)](https://marginlumen.com/services/) ([llms.txt](https://marginlumen.com/llms.txt) · [agent.json](https://marginlumen.com/.well-known/agent.json) · [openapi.json](https://marginlumen.com/openapi.json))
- **All 5 Public Apify Actors:** [apify.com/0xnut6](https://apify.com/0xnut6) · **Free n8n Templates:** [kentsmallt.github.io/apify-n8n-templates](https://kentsmallt.github.io/apify-n8n-templates/)
- **Related One-Time Pro Kits on Gumroad:** [ShopSpy Shopify Inspector Pro ($19 Lifetime)](https://nutty230.gumroad.com/l/shopspy-shopify-pro) · [E-Commerce Profit & CRO Kit ($19)](https://nutty230.gumroad.com/l/ecommerce-profit-cro-kit) · [All kits at nutty230.gumroad.com](https://nutty230.gumroad.com/)
- **Verify Builder Identity:** [GitHub `kentsmallt`](https://github.com/kentsmallt) · [X `@0xnut6`](https://x.com/0xnut6) (Ex-Acer mobile firmware R&D engineer)

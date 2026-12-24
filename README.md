# Shopify Store & Product Pricing Intelligence Extractor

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

## Quick Start (Local)
```bash
pip install -r requirements.txt
python3 -m src https://www.allbirds.com
pytest -v
```

## License
MIT

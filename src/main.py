"""Apify Actor entrypoint with Pay-Per-Event (PPE) charging and local CLI fallback."""

from __future__ import annotations

import asyncio
import json
import sys
from typing import Any

from .extractor import extract_batch

DEFAULT_URLS = ["https://www.allbirds.com"]


async def run_actor(actor_input: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    """Execute Shopify store extraction using Apify SDK when available, or standalone locally."""
    try:
        from apify import Actor  # type: ignore
    except ImportError:
        Actor = None

    if Actor is None or actor_input is not None:
        inp = actor_input or {}
        urls = inp.get("urls") or DEFAULT_URLS
        return await extract_batch(
            urls,
            product_limit=int(inp.get("productLimit", 250)),
            max_products_sample=int(inp.get("maxProductsSample", 10)),
            max_concurrency=int(inp.get("maxConcurrency", 5)),
            timeout_seconds=float(inp.get("timeoutSeconds", 12)),
        )

    async with Actor:
        inp = await Actor.get_input() or {}
        urls = inp.get("urls") or DEFAULT_URLS
        product_limit = int(inp.get("productLimit", 250))
        max_products_sample = int(inp.get("maxProductsSample", 10))
        max_concurrency = int(inp.get("maxConcurrency", 5))
        timeout_seconds = float(inp.get("timeoutSeconds", 12))

        Actor.log.info(f"Extracting Shopify store & pricing intelligence for {len(urls)} URL(s)...")
        results = await extract_batch(
            urls,
            product_limit=product_limit,
            max_products_sample=max_products_sample,
            max_concurrency=max_concurrency,
            timeout_seconds=timeout_seconds,
        )

        for item in results:
            await Actor.push_data(item)
            if item.get("status") == "ok" and item.get("charged"):
                try:
                    await Actor.charge(event_name="extract-store", count=1)
                except Exception as exc:
                    Actor.log.debug(f"PPE charge skipped/local mode: {exc}")

        ok_count = sum(1 for r in results if r.get("status") == "ok")
        Actor.log.info(f"Completed: {ok_count}/{len(results)} storefronts extracted cleanly.")
        return results


def main() -> None:
    if len(sys.argv) > 1:
        urls = sys.argv[1:]
        results = asyncio.run(run_actor({"urls": urls}))
        print(json.dumps(results, indent=2))
    else:
        asyncio.run(run_actor())


if __name__ == "__main__":
    main()

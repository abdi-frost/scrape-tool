import logging
import httpx
from datetime import datetime
from db import websites_collection, queries_collection, logs_collection
from search_providers import search as provider_search, get_provider

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

async def scrape_duckduckgo(query: str, max_results=10):
    logger = logging.getLogger(__name__)
    provider = get_provider()
    logger.info("Scrape start: provider='%s' query='%s' max_results=%d", provider, query, max_results)
    error_count = 0
    async with httpx.AsyncClient(timeout=httpx.Timeout(15.0), follow_redirects=True) as client:
        last_exc = None
        links = []
        for attempt in range(1, 4):
            try:
                logger.debug("Provider '%s' fetching results (attempt %d)", provider, attempt)
                links = await provider_search(query, client)
                logger.info("Provider '%s' returned %d links", provider, len(links))
                break
            except (httpx.ConnectTimeout, httpx.ReadTimeout) as e:
                error_count += 1
                last_exc = e
                wait = 2 ** attempt
                logger.warning("Timeout from provider '%s' (attempt %d). Retrying in %ds", provider, attempt, wait)
                import asyncio
                await asyncio.sleep(wait)
            except httpx.HTTPError as e:
                error_count += 1
                last_exc = e
                logger.error("HTTP error from provider '%s' on attempt %d: %s", provider, attempt, e)
                break
            except Exception as e:
                error_count += 1
                last_exc = e
                logger.exception("Unexpected error from provider '%s' (attempt %d)", provider, attempt)
                break
        else:
            # exhausted retries
            logger.error("Failed to fetch results for query='%s' after retries: %s", query, last_exc)
            try:
                await logs_collection.insert_one({
                    "query": query,
                    "provider": provider,
                    "run_at": datetime.utcnow(),
                    "new_sites": 0,
                    "errors": error_count,
                    "error_type": type(last_exc).__name__ if last_exc else None,
                    "message": str(last_exc) if last_exc else None,
                })
            except Exception:
                logger.exception("Failed to persist failure log for query '%s'", query)
            return 0

    links = list(dict.fromkeys(links))  # de-duplicate, preserve order
    logger.info("Parsed %d result links for query='%s'", len(links), query)

    new_count = 0
    for link in links[:max_results]:
        doc = {
            "url": link,
            "query": query,
            "source": provider,
            "scraped_at": datetime.utcnow(),
            "status": "new"
        }
        try:
            await websites_collection.insert_one(doc)
            new_count += 1
            logger.debug("Inserted new website: %s", link)
        except Exception:
            logger.debug("Duplicate or insert failed for: %s", link)

    # Update query stats
    try:
        await queries_collection.update_one(
            {"query": query},
            {"$set": {"last_run": datetime.utcnow()}, "$inc": {"run_count": 1}}
        )
        logger.info("Updated query stats for '%s' (provider='%s' new_count=%d errors=%d)", query, provider, new_count, error_count)
    except Exception:
        logger.exception("Failed to update query stats for '%s'", query)

    # Log scrape
    try:
        await logs_collection.insert_one({
            "query": query,
            "provider": provider,
            "run_at": datetime.utcnow(),
            "new_sites": new_count,
            "errors": error_count
        })
        logger.info("Scrape log inserted for '%s' (provider='%s' new_sites=%d errors=%d)", query, provider, new_count, error_count)
    except Exception:
        logger.exception("Failed to insert scrape log for '%s'", query)

    return new_count

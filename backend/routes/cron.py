import logging
from fastapi import APIRouter
from queries import generate_queries
from scrapper import scrape_duckduckgo
from db import queries_collection
import asyncio

router = APIRouter()

@router.get("/cron/scrape")
async def run_scraper():
    logger = logging.getLogger(__name__)
    logger.info("Cron scrape triggered")
    # Step 1: Generate queries
    try:
        await generate_queries()
        logger.info("Query generation complete")
    except Exception:
        logger.exception("Query generation failed")
        return {"message": "Query generation failed"}

    # Step 2: Get queries that haven't run recently
    try:
        queries_cursor = queries_collection.find().sort("last_run", 1)
        queries = [q["query"] async for q in queries_cursor]
        logger.info("Loaded %d queries to scrape", len(queries))
    except Exception:
        logger.exception("Failed to load queries")
        return {"message": "Failed to load queries"}

    # Step 3: Scrape all queries async
    try:
        results = await asyncio.gather(*[scrape_duckduckgo(q) for q in queries], return_exceptions=True)
        # Log any exceptions returned by gather
        for q, res in zip(queries, results):
            if isinstance(res, Exception):
                logger.error("Scrape failed for '%s': %s", q, res)
    except Exception:
        logger.exception("Scraping tasks failed to execute")
        return {"message": "Scraping tasks failed"}

    # Filter out exceptions for sum
    total_new = sum(r for r in results if isinstance(r, int))
    logger.info("Scraping done. New websites added: %d", total_new)
    return {"message": f"Scraping done. {total_new} new websites added."}

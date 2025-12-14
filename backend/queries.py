import logging
from db import queries_collection
from datetime import datetime

logger = logging.getLogger(__name__)

footprints = [
    "Powered by WordPress",
    # "Website by",
    # "© 2014",
    # "© 2015",
]

niches = [
    # "dentist",
    # "law firm",
    # "real estate",
    "construction",
]

locations = [
    # "Texas",
    # "California",
    "Florida",
    # "Ontario",
    # "London",
    # "Sydney",
]

async def generate_queries():
    queries = []
    for f in footprints:
        for n in niches:
            for l in locations:
                queries.append(f'{f} "{n}" "{l}"')

    for q in queries:
        # Insert into MongoDB if not exists
        try:
            await queries_collection.update_one(
                {"query": q},
                {"$setOnInsert": {"query": q, "last_run": None, "run_count": 0}},
                upsert=True
            )
            logger.debug("Upserted query: %s", q)
        except Exception:
            logger.exception("Failed to upsert query: %s", q)
    logger.info("Generated %d queries", len(queries))
    logger.debug("Queries list: %s", queries)
    return len(queries)

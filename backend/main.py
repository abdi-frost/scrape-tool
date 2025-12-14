import logging
from fastapi import FastAPI
from db import websites_collection
from datetime import datetime
from routes.cron import router as cron

# Basic logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Lead Finder Backend")

app.include_router(cron)
@app.get("/")
async def root():
    logger.info("Root endpoint called")
    return {
        "message": "Lead Finder backend is running!",
        "status": "ok",
        "success": True,
        "timestamp": datetime.now()
    }

@app.get("/test-db")
async def test_db():
    # Insert test doc
    test_doc = {"test": "ok", "timestamp": datetime.now()}
    try:
        logger.info("Inserting test document into websites_collection")
        result = await websites_collection.insert_one(test_doc, unique=True)
        logger.info("Test document inserted: %s", result.inserted_id)
        return {"inserted_id": str(result.inserted_id)}
    except Exception as e:
        logger.exception("Failed to insert test document")
        return {"error": str(e)}

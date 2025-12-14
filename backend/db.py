import os
import logging
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI")
DB_NAME = os.getenv("DB_NAME", "lead_finder")

logger = logging.getLogger(__name__)

try:
	logger.info("Connecting to MongoDB: db=%s", DB_NAME)
	client = AsyncIOMotorClient(MONGODB_URI)
	db = client[DB_NAME]
	logger.info("MongoDB connection established")
except Exception:
	logger.exception("MongoDB connection failed")
	raise

# Example collections
websites_collection = db["websites"]
queries_collection = db["queries"]
logs_collection = db["scrape_logs"]

logger.info("Collections ready: websites, queries, scrape_logs")

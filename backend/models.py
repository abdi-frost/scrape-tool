from pydantic import BaseModel, HttpUrl
from datetime import datetime
from typing import Optional

class WebsiteModel(BaseModel):
    url: HttpUrl
    query: str
    source: str
    scraped_at: datetime = datetime.utcnow()
    status: str = "new"

class QueryModel(BaseModel):
    query: str
    last_run: Optional[datetime] = None
    run_count: int = 0

class ScrapeLogModel(BaseModel):
    query: str
    run_at: datetime = datetime.utcnow()
    new_sites: int
    errors: int

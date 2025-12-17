from pydantic import BaseModel, HttpUrl
from typing import List, Optional
from datetime import datetime

class CrawlRequest(BaseModel):
    url: HttpUrl
    max_pages: Optional[int] = 50

class CrawlStatus(BaseModel):
    website_id: str
    status: str
    pages_crawled: int
    total_pages: int
    current_page: Optional[str] = None
    message: Optional[str] = None

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    website_id: str
    message: str
    history: Optional[List[ChatMessage]] = []

class SourceCitation(BaseModel):
    page_url: str
    page_title: str
    snippet: str
    relevance_score: float

class ChatResponse(BaseModel):
    response: str
    sources: List[SourceCitation]
    website_id: str

class WebsiteInfo(BaseModel):
    website_id: str
    base_url: str
    pages_indexed: int
    last_crawled: datetime
    title: Optional[str] = None

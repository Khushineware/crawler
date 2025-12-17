from fastapi import APIRouter, BackgroundTasks, HTTPException
from app.models.schemas import CrawlRequest, CrawlStatus, WebsiteInfo
from app.utils.crawler import WebCrawler
from app.utils.text_processor import TextProcessor
from app.services.vector_store import VectorStoreService
import hashlib
import json
import os
from datetime import datetime
from typing import Dict

router = APIRouter(prefix="/crawl", tags=["crawl"])

crawl_statuses: Dict[str, CrawlStatus] = {}

def generate_website_id(url: str) -> str:
    return hashlib.md5(url.encode()).hexdigest()[:12]

async def crawl_and_index(url: str, website_id: str, max_pages: int, huggingface_api_key: str):
    try:
        crawl_statuses[website_id] = CrawlStatus(
            website_id=website_id,
            status="crawling",
            pages_crawled=0,
            total_pages=max_pages,
            message="Starting crawl..."
        )
        
        async def progress_callback(pages_crawled: int, current_page: str):
            crawl_statuses[website_id].pages_crawled = pages_crawled
            crawl_statuses[website_id].current_page = current_page
            crawl_statuses[website_id].message = f"Crawling page {pages_crawled}/{max_pages}"
        
        crawler = WebCrawler(url, max_pages)
        documents = await crawler.crawl(progress_callback)
        
        crawl_statuses[website_id].status = "processing"
        crawl_statuses[website_id].message = "Processing text and creating embeddings..."
        
        processor = TextProcessor()
        chunks = processor.process_documents(documents)
        
        crawl_statuses[website_id].message = "Generating embeddings and storing in vector database..."
        
        vector_service = VectorStoreService(huggingface_api_key)
        vector_service.create_vector_store(chunks, website_id)
        
        metadata = {
            "website_id": website_id,
            "base_url": url,
            "pages_indexed": len(documents),
            "last_crawled": datetime.now().isoformat(),
            "title": documents[0]["title"] if documents else url
        }
        
        metadata_path = f"storage/faiss_indexes/{website_id}/metadata.json"
        os.makedirs(os.path.dirname(metadata_path), exist_ok=True)
        with open(metadata_path, "w") as f:
            json.dump(metadata, f)
        
        crawl_statuses[website_id].status = "completed"
        crawl_statuses[website_id].message = f"Successfully indexed {len(documents)} pages"
        crawl_statuses[website_id].total_pages = len(documents)
        
    except Exception as e:
        crawl_statuses[website_id].status = "failed"
        crawl_statuses[website_id].message = f"Error: {str(e)}"

@router.post("/start")
async def start_crawl(
    request: CrawlRequest,
    background_tasks: BackgroundTasks
):
    url = str(request.url)
    website_id = generate_website_id(url)
    
    openai_api_key = os.getenv("OPENAI_API_KEY")
    if not openai_api_key:
        raise HTTPException(status_code=500, detail="OpenAI API key not configured")
    
    if website_id in crawl_statuses and crawl_statuses[website_id].status == "crawling":
        raise HTTPException(status_code=400, detail="Crawl already in progress for this URL")
    
    background_tasks.add_task(
        crawl_and_index,
        url,
        website_id,
        request.max_pages,
        openai_api_key
    )
    
    return {
        "website_id": website_id,
        "status": "started",
        "message": "Crawl initiated"
    }

@router.get("/status/{website_id}")
async def get_crawl_status(website_id: str):
    if website_id not in crawl_statuses:
        raise HTTPException(status_code=404, detail="Crawl status not found")
    
    return crawl_statuses[website_id]

@router.get("/info/{website_id}")
async def get_website_info(website_id: str):
    metadata_path = f"storage/faiss_indexes/{website_id}/metadata.json"
    
    if not os.path.exists(metadata_path):
        raise HTTPException(status_code=404, detail="Website not found")
    
    with open(metadata_path, "r") as f:
        metadata = json.load(f)
    
    return WebsiteInfo(**metadata)
from fastapi import APIRouter, BackgroundTasks, HTTPException
from app.models.schemas import CrawlRequest, CrawlStatus, WebsiteInfo
from app.utils.crawler import WebCrawler
from app.utils.text_processor import TextProcessor
from app.services.vector_store import VectorStoreService
import hashlib
import json
import os
from datetime import datetime
from typing import Dict

router = APIRouter(prefix="/crawl", tags=["crawl"])

crawl_statuses: Dict[str, CrawlStatus] = {}

def generate_website_id(url: str) -> str:
    return hashlib.md5(url.encode()).hexdigest()[:12]

async def crawl_and_index(url: str, website_id: str, max_pages: int, huggingface_api_key: str):
    try:
        crawl_statuses[website_id] = CrawlStatus(
            website_id=website_id,
            status="crawling",
            pages_crawled=0,
            total_pages=max_pages,
            message="Starting crawl..."
        )
        
        async def progress_callback(pages_crawled: int, current_page: str):
            crawl_statuses[website_id].pages_crawled = pages_crawled
            crawl_statuses[website_id].current_page = current_page
            crawl_statuses[website_id].message = f"Crawling page {pages_crawled}/{max_pages}"
        
        crawler = WebCrawler(url, max_pages)
        documents = await crawler.crawl(progress_callback)
        
        crawl_statuses[website_id].status = "processing"
        crawl_statuses[website_id].message = "Processing text and creating embeddings..."
        
        processor = TextProcessor()
        chunks = processor.process_documents(documents)
        
        crawl_statuses[website_id].message = "Generating embeddings and storing in vector database..."
        
        vector_service = VectorStoreService(huggingface_api_key)
        vector_service.create_vector_store(chunks, website_id)
        
        metadata = {
            "website_id": website_id,
            "base_url": url,
            "pages_indexed": len(documents),
            "last_crawled": datetime.now().isoformat(),
            "title": documents[0]["title"] if documents else url
        }
        
        metadata_path = f"storage/faiss_indexes/{website_id}/metadata.json"
        os.makedirs(os.path.dirname(metadata_path), exist_ok=True)
        with open(metadata_path, "w") as f:
            json.dump(metadata, f)
        
        crawl_statuses[website_id].status = "completed"
        crawl_statuses[website_id].message = f"Successfully indexed {len(documents)} pages"
        crawl_statuses[website_id].total_pages = len(documents)
        
    except Exception as e:
        crawl_statuses[website_id].status = "failed"
        crawl_statuses[website_id].message = f"Error: {str(e)}"

@router.post("/start")
async def start_crawl(
    request: CrawlRequest,
    background_tasks: BackgroundTasks
):
    url = str(request.url)
    website_id = generate_website_id(url)
    
    huggingface_api_key = os.getenv("HUGGINGFACE_API_KEY")
    if not huggingface_api_key:
        raise HTTPException(status_code=500, detail="Hugging Face API key not configured")
    
    if website_id in crawl_statuses and crawl_statuses[website_id].status == "crawling":
        raise HTTPException(status_code=400, detail="Crawl already in progress for this URL")
    
    background_tasks.add_task(
        crawl_and_index,
        url,
        website_id,
        request.max_pages,
        huggingface_api_key
    )
    
    return {
        "website_id": website_id,
        "status": "started",
        "message": "Crawl initiated"
    }

@router.get("/status/{website_id}")
async def get_crawl_status(website_id: str):
    if website_id not in crawl_statuses:
        raise HTTPException(status_code=404, detail="Crawl status not found")
    
    return crawl_statuses[website_id]

@router.get("/info/{website_id}")
async def get_website_info(website_id: str):
    metadata_path = f"storage/faiss_indexes/{website_id}/metadata.json"
    
    if not os.path.exists(metadata_path):
        raise HTTPException(status_code=404, detail="Website not found")
    
    with open(metadata_path, "r") as f:
        metadata = json.load(f)
    
    return WebsiteInfo(**metadata)

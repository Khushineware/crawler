from playwright.async_api import async_playwright, Browser, Page
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from typing import Set, List, Dict
import asyncio
import re

class WebCrawler:
    def __init__(self, base_url: str, max_pages: int = 50):
        self.base_url = base_url
        self.max_pages = max_pages
        self.visited_urls: Set[str] = set()
        self.crawled_data: List[Dict[str, str]] = []
        self.base_domain = urlparse(base_url).netloc
        
    def is_valid_url(self, url: str) -> bool:
        parsed = urlparse(url)
        return (
            parsed.netloc == self.base_domain and
            not url.endswith(('.pdf', '.jpg', '.jpeg', '.png', '.gif', '.zip', '.exe')) and
            '#' not in url
        )
    
    def clean_text(self, html: str) -> str:
        soup = BeautifulSoup(html, 'lxml')
        
        for element in soup(['script', 'style', 'nav', 'footer', 'header', 'aside', 'iframe', 'noscript']):
            element.decompose()
        
        for element in soup.find_all(class_=re.compile(r'(ad|advertisement|banner|cookie|popup)', re.I)):
            element.decompose()
            
        text = soup.get_text(separator='\n', strip=True)
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        cleaned_text = '\n'.join(lines)
        
        return cleaned_text
    
    def extract_links(self, html: str, current_url: str) -> List[str]:
        soup = BeautifulSoup(html, 'lxml')
        links = []
        
        for anchor in soup.find_all('a', href=True):
            href = anchor['href']
            absolute_url = urljoin(current_url, href)
            
            if self.is_valid_url(absolute_url) and absolute_url not in self.visited_urls:
                links.append(absolute_url)
        
        return links
    
    async def crawl_page(self, page: Page, url: str) -> Dict[str, str]:
        try:
            await page.goto(url, wait_until='networkidle', timeout=30000)
            html = await page.content()
            
            title = await page.title()
            cleaned_text = self.clean_text(html)
            links = self.extract_links(html, url)
            
            return {
                'url': url,
                'title': title,
                'content': cleaned_text,
                'links': links
            }
        except Exception as e:
            print(f"Error crawling {url}: {str(e)}")
            return None
    
    async def crawl(self, progress_callback=None):
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            
            urls_to_crawl = [self.base_url]
            
            while urls_to_crawl and len(self.visited_urls) < self.max_pages:
                current_url = urls_to_crawl.pop(0)
                
                if current_url in self.visited_urls:
                    continue
                
                self.visited_urls.add(current_url)
                
                if progress_callback:
                    await progress_callback(len(self.visited_urls), current_url)
                
                page_data = await self.crawl_page(page, current_url)
                
                if page_data:
                    self.crawled_data.append({
                        'url': page_data['url'],
                        'title': page_data['title'],
                        'content': page_data['content']
                    })
                    
                    for link in page_data['links']:
                        if link not in self.visited_urls and link not in urls_to_crawl:
                            urls_to_crawl.append(link)
            
            await browser.close()
            
        return self.crawled_data

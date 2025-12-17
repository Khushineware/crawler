export interface CrawlStatus {
  website_id: string;
  status: 'crawling' | 'processing' | 'completed' | 'failed';
  pages_crawled: number;
  total_pages: number;
  current_page?: string;
  message?: string;
}

export interface WebsiteInfo {
  website_id: string;
  base_url: string;
  pages_indexed: number;
  last_crawled: string;
  title?: string;
}

export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
}

export interface SourceCitation {
  page_url: string;
  page_title: string;
  snippet: string;
  relevance_score: number;
}

export interface ChatResponse {
  response: string;
  sources: SourceCitation[];
  website_id: string;
}

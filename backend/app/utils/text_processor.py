from typing import List, Dict
import tiktoken

class TextProcessor:
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.encoding = tiktoken.get_encoding("cl100k_base")
    
    def count_tokens(self, text: str) -> int:
        return len(self.encoding.encode(text))
    
    def split_into_chunks(self, text: str, metadata: Dict) -> List[Dict]:
        tokens = self.encoding.encode(text)
        chunks = []
        
        start = 0
        while start < len(tokens):
            end = min(start + self.chunk_size, len(tokens))
            chunk_tokens = tokens[start:end]
            chunk_text = self.encoding.decode(chunk_tokens)
            
            chunks.append({
                'text': chunk_text,
                'metadata': {
                    **metadata,
                    'chunk_index': len(chunks),
                    'token_count': len(chunk_tokens)
                }
            })
            
            start = end - self.chunk_overlap if end < len(tokens) else end
        
        return chunks
    
    def process_documents(self, documents: List[Dict]) -> List[Dict]:
        all_chunks = []
        
        for doc in documents:
            if not doc.get('content') or len(doc['content'].strip()) < 50:
                continue
            
            metadata = {
                'url': doc['url'],
                'title': doc['title']
            }
            
            chunks = self.split_into_chunks(doc['content'], metadata)
            all_chunks.extend(chunks)
        
        return all_chunks

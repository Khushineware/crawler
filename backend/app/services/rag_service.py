from openai import OpenAI
from typing import List, Dict
from .vector_store import VectorStoreService

class RAGService:
    def __init__(self, openai_api_key: str, huggingface_api_key: str = None):
        self.client = OpenAI(api_key=openai_api_key)
        self.vector_store_service = VectorStoreService(huggingface_api_key)
    
    def format_context(self, search_results: List[Dict]) -> str:
        context_parts = []
        
        for i, result in enumerate(search_results, 1):
            context_parts.append(
                f"[Source {i}] URL: {result['metadata']['url']}\n"
                f"Title: {result['metadata']['title']}\n"
                f"Content: {result['content']}\n"
            )
        
        return "\n\n".join(context_parts)
    
    def create_prompt(self, query: str, context: str, history: List[Dict]) -> List[Dict]:
        system_message = {
            "role": "system",
            "content": """You are a helpful AI assistant that answers questions based ONLY on the provided website content.

STRICT RULES:
1. Answer ONLY using information from the provided context
2. If the answer is not in the context, respond with: "I couldn't find information about that on this website."
3. Always cite which source(s) you used (e.g., "According to Source 1...")
4. Be concise and accurate
5. Do not make assumptions or add information not present in the context
6. For follow-up questions, use the conversation history for context"""
        }
        
        messages = [system_message]
        
        for msg in history[-6:]:
            messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })
        
        user_message = {
            "role": "user",
            "content": f"""Context from the website:

{context}

User question: {query}

Please answer based only on the context above."""
        }
        
        messages.append(user_message)
        
        return messages
    
    def generate_response(
        self,
        website_id: str,
        query: str,
        history: List[Dict] = None
    ) -> Dict:
        history = history or []
        
        search_results = self.vector_store_service.similarity_search(
            website_id=website_id,
            query=query,
            k=4
        )
        
        if not search_results:
            return {
                "response": "I couldn't find any relevant information on this website.",
                "sources": []
            }
        
        context = self.format_context(search_results)
        messages = self.create_prompt(query, context, history)
        
        response = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=0.3,
            max_tokens=500
        )
        
        answer = response.choices[0].message.content
        
        sources = []
        seen_urls = set()
        for result in search_results:
            url = result['metadata']['url']
            if url not in seen_urls:
                sources.append({
                    "page_url": url,
                    "page_title": result['metadata']['title'],
                    "snippet": result['content'][:200] + "...",
                    "relevance_score": round(1 / (1 + result['score']), 3)
                })
                seen_urls.add(url)
        
        return {
            "response": answer,
            "sources": sources[:3]
        }

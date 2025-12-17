from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.schema import Document
from typing import List, Dict
import os

class VectorStoreService:
    def __init__(self, huggingface_api_key: str = None):
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True}
        )
        self.storage_path = "storage/faiss_indexes"
        os.makedirs(self.storage_path, exist_ok=True)
    
    def create_vector_store(self, chunks: List[Dict], website_id: str) -> FAISS:
        documents = [
            Document(
                page_content=chunk['text'],
                metadata=chunk['metadata']
            )
            for chunk in chunks
        ]
        
        vector_store = FAISS.from_documents(documents, self.embeddings)
        
        index_path = os.path.join(self.storage_path, website_id)
        vector_store.save_local(index_path)
        
        return vector_store
    
    def load_vector_store(self, website_id: str) -> FAISS:
        index_path = os.path.join(self.storage_path, website_id)
        
        if not os.path.exists(index_path):
            raise ValueError(f"Vector store for website_id {website_id} not found")
        
        vector_store = FAISS.load_local(
            index_path,
            self.embeddings,
            allow_dangerous_deserialization=True
        )
        
        return vector_store
    
    def similarity_search(self, website_id: str, query: str, k: int = 4) -> List[Dict]:
        vector_store = self.load_vector_store(website_id)
        
        results = vector_store.similarity_search_with_score(query, k=k)
        
        formatted_results = []
        for doc, score in results:
            formatted_results.append({
                'content': doc.page_content,
                'metadata': doc.metadata,
                'score': float(score)
            })
        
        return formatted_results

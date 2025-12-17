from fastapi import APIRouter, HTTPException
from app.models.schemas import ChatRequest, ChatResponse
from app.services.rag_service import RAGService
import os

router = APIRouter(prefix="/chat", tags=["chat"])

@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    openai_api_key = os.getenv("OPENAI_API_KEY")
    huggingface_api_key = os.getenv("HUGGINGFACE_API_KEY")
    if not openai_api_key:
        raise HTTPException(status_code=500, detail="OpenAI API key not configured")
    
    metadata_path = f"storage/faiss_indexes/{request.website_id}/metadata.json"
    if not os.path.exists(metadata_path):
        raise HTTPException(status_code=404, detail="Website not indexed. Please crawl the website first.")
    
    try:
        rag_service = RAGService(openai_api_key, huggingface_api_key)
        
        history = [{"role": msg.role, "content": msg.content} for msg in request.history]
        
        result = rag_service.generate_response(
            website_id=request.website_id,
            query=request.message,
            history=history
        )
        
        return ChatResponse(
            response=result["response"],
            sources=result["sources"],
            website_id=request.website_id
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating response: {str(e)}")

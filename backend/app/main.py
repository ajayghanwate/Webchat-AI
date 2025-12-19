from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.models import CrawlRequest, CrawlResponse, ChatRequest, ChatResponse
from app.crawler import crawl_website
from app.rag import build_vector_store, answer_question

# Initialize the FastAPI application
app = FastAPI(
    title="Automated Website to RAG Chatbot",
    description="Backend API for crawling websites and generating RAG-based chatbots.",
    version="1.0.0"
)

# Configure CORS (Cross-Origin Resource Sharing)
origins = [
    "*",  # Allow all origins for the hackathon demo
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True, 
    allow_methods=["*"],    
    allow_headers=["*"],    
)

@app.get("/")
async def health_check():
    """
    Health Check Endpoint
    """
    return {
        "status": "active", 
        "message": "Backend is running! Ready to power the RAG Chatbot."
    }

@app.post("/crawl", response_model=CrawlResponse)
async def api_crawl_website(request: CrawlRequest):
    """
    Endpoint to trigger website crawling and index creation.
    """
    url = request.url
    if not url.startswith("http"):
        raise HTTPException(status_code=400, detail="Invalid URL provided. Must start with http or https.")
    
    # 1. Crawl the website
    text_content = crawl_website(url)
    
    if not text_content:
        raise HTTPException(status_code=500, detail="Failed to crawl the website or found no visible text.")
        
    # 2. Build the vector store (RAG Index)
    try:
        build_vector_store(text_content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to build vector store: {str(e)}")
    
    return CrawlResponse(
        status="success",
        message=f"Successfully crawled {url} and built RAG knowledge base."
    )

@app.post("/chat", response_model=ChatResponse)
async def api_chat(request: ChatRequest):
    """
    Endpoint to ask questions to the RAG Chatbot.
    """
    question = request.question
    chat_history = request.chat_history
    
    if not question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
        
    # 3. Generate answer using RAG
    try:
        answer = answer_question(question, chat_history)
    except Exception as e:
        # In case the RAG system fails, return a generic error or re-raise
        raise HTTPException(status_code=500, detail=f"Error generating answer: {str(e)}")
        
    return ChatResponse(answer=answer)

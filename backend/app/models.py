from pydantic import BaseModel
from typing import List, Optional

class CrawlRequest(BaseModel):
    url: str

class CrawlResponse(BaseModel):
    message: str
    status: str

class ChatRequest(BaseModel):
    question: str
    chat_history: Optional[List[dict]] = [] # List of message dicts e.g. [{"role": "user", "content": "hi"}]

class ChatResponse(BaseModel):
    answer: str

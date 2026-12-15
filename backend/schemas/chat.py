from pydantic import BaseModel


class ChatQueryRequest(BaseModel):
    organization_id: str
    chatbot_id: str
    question: str
from pydantic import BaseModel


class ChatbotCreate(BaseModel):
    organization_id: str
    name: str
    description: str | None = None


class ChatbotResponse(BaseModel):
    id: str
    organization_id: str
    name: str
    description: str | None = None
    status: str
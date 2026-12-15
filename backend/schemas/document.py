from pydantic import BaseModel


class DocumentResponse(BaseModel):
    id: str
    organization_id: str
    chatbot_id: str
    filename: str
    status: str
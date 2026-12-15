from fastapi import FastAPI
from backend.api.v1.health import router as health_router
from backend.api.v1.auth import router as auth_router
from backend.api.v1.organizations import router as organization_router
from backend.api.v1.chatbots import router as chatbot_router
from backend.api.v1.documents import router as document_router
from backend.api.v1.chat import router as chat_router



app = FastAPI(
    title="Multi-Tenant RAG Chatbot Platform",
    description="Backend API for an embeddable RAG chatbot platform",
    version="1.0.0"
)

# Connect the health router
app.include_router(auth_router)
app.include_router(health_router)
app.include_router(organization_router)
app.include_router(chatbot_router)
app.include_router(document_router)
app.include_router(chat_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to Multi-Tenant RAG Chatbot Platform!",
        "status": "Backend is running successfully"
    }
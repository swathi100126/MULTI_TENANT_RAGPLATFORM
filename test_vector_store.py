from database.connection import get_supabase_client
from rag.ingestion import ingest_pdf
from database.vector_store import store_document_chunks

db = get_supabase_client()

# 1. Create a test organisation
org = db.table("organizations").insert({
    "name": "Test College",
    "industry": "Education"
}).execute()

org_id = org.data[0]["id"]

# 2. Create a test chatbot
bot = db.table("chatbots").insert({
    "organization_id": org_id,
    "name": "College Assistant",
    "description": "Test chatbot",
    "status": "draft"
}).execute()

bot_id = bot.data[0]["id"]

# 3. Create a test document record
doc = db.table("documents").insert({
    "organization_id": org_id,
    "chatbot_id": bot_id,
    "filename": "sample.pdf",
    "status": "processing"
}).execute()

doc_id = doc.data[0]["id"]

# 4. Process the PDF and generate embeddings
with open("sample.pdf", "rb") as file:
    result = ingest_pdf(file.read())

# 5. Store chunks and embeddings
saved = store_document_chunks(
    organization_id=org_id,
    chatbot_id=bot_id,
    document_id=doc_id,
    chunks=result["chunks"],
    embeddings=result["embeddings"]
)

print("Organisation ID:", org_id)
print("Chatbot ID:", bot_id)
print("Document ID:", doc_id)
print("Chunks stored:", len(saved))
print("SUCCESS: Embeddings stored in Supabase!")
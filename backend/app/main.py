from fastapi import FastAPI
from app.database.base import Base
from app.database.session import engine
# Import models so SQLAlchemy registers their tables
from app.models import User, Department, Conversation, Message, Feedback
from app.api.v1.router import api_router
from app.api.v1.endpoints import documents

# Starter convenience. For team/production, use Alembic migrations.
Base.metadata.create_all(bind=engine)

app = FastAPI(title="EnterpriseIQ API", version="1.0.0")
app.include_router(api_router, prefix="/api/v1")
app.include_router(documents.router, prefix="/api/v1")

@app.get("/")
def root():
    return {"message": "EnterpriseIQ API running"}
@app.get("/health")
def health():
    return {"status": "ok"}

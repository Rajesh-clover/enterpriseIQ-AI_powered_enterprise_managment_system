from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.conversation import Conversation
from app.models.message import Message
from app.schemas.conversation import ConversationRequest, ConversationResponse, MessageRequest, MessageResponse

router = APIRouter()
def get_owned(conversation_id: int, current: User, db: Session):
    c = db.get(Conversation, conversation_id)
    if not c: raise HTTPException(404, "Conversation not found")
    if c.user_id != current.id and current.role != "ADMIN": raise HTTPException(403, "No access to this conversation")
    return c
@router.post("", response_model=ConversationResponse, status_code=201)
def create(data: ConversationRequest, db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    c = Conversation(title=data.title, user_id=current.id); db.add(c); db.commit(); db.refresh(c); return c
@router.get("", response_model=list[ConversationResponse])
def list_mine(db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    q = db.query(Conversation)
    if current.role != "ADMIN": q = q.filter(Conversation.user_id == current.id)
    return q.order_by(Conversation.updated_at.desc()).all()
@router.get("/{conversation_id}/messages", response_model=list[MessageResponse])
def messages(conversation_id: int, db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    c = get_owned(conversation_id, current, db)
    return db.query(Message).filter(Message.conversation_id == c.id).order_by(Message.created_at).all()
@router.post("/{conversation_id}/messages", response_model=MessageResponse, status_code=201)
def add_message(conversation_id: int, data: MessageRequest, db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    c = get_owned(conversation_id, current, db)
    m = Message(conversation_id=c.id, role=data.role, content=data.content); db.add(m); db.commit(); db.refresh(m); return m
@router.patch("/{conversation_id}", response_model=ConversationResponse)
def rename(conversation_id: int, data: ConversationRequest, db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    c = get_owned(conversation_id, current, db); c.title = data.title; db.commit(); db.refresh(c); return c
@router.delete("/{conversation_id}", status_code=204)
def delete(conversation_id: int, db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    c = get_owned(conversation_id, current, db); db.delete(c); db.commit()

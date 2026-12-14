from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.core.security import get_current_user, require_admin
from app.models.user import User
from app.models.message import Message
from app.models.conversation import Conversation
from app.models.feedback import Feedback
from app.schemas.feedback import FeedbackRequest

router = APIRouter()
@router.post("", status_code=201)
def submit(data: FeedbackRequest, db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    m = db.get(Message, data.message_id)
    if not m: raise HTTPException(404, "Message not found")
    c = db.get(Conversation, m.conversation_id)
    if c.user_id != current.id: raise HTTPException(403, "Feedback only allowed for own conversation")
    if m.role != "assistant": raise HTTPException(400, "Feedback only allowed on assistant messages")
    if db.query(Feedback).filter(Feedback.message_id == m.id).first(): raise HTTPException(409, "Feedback already exists")
    item = Feedback(user_id=current.id, **data.model_dump()); db.add(item); db.commit(); db.refresh(item)
    return {"id": item.id, "message": "Feedback recorded"}
@router.get("")
def feedback_list(db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    return db.query(Feedback).order_by(Feedback.created_at.desc()).all()

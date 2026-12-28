import os
import secrets
from typing import Literal
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, Field
from agent import agent
from db import get_connection
load_dotenv()
app = FastAPI(title="StorePilot AI")
admin_header = APIKeyHeader(name="X-Admin-Key")
def require_admin(key: str = Depends(admin_header)):
    expected = os.getenv("ADMIN_KEY")
    if not expected or not secrets.compare_digest(key.encode(), expected.encode()):
        raise HTTPException(status_code=401, detail="Invalid admin key")
@app.get("/")
def home():
    return {"message": "StorePilot AI backend is running"}
@app.get("/products")
def list_products():
    with get_connection() as conn:
        return conn.execute(
            "SELECT id, name, price, stock FROM products ORDER BY id"
        ).fetchall()
@app.get("/admin/returns", dependencies=[Depends(require_admin)])
def list_returns():
    with get_connection() as conn:
        return conn.execute(
            """
            SELECT rr.id, o.order_number, p.name AS product, rr.reason, rr.status
            FROM return_requests rr
            JOIN order_items oi ON oi.id = rr.order_item_id
            JOIN orders o ON o.id = oi.order_id
            JOIN products p ON p.id = oi.product_id
            ORDER BY rr.id
            """
        ).fetchall()
@app.post("/admin/returns/{return_id}/{decision}", dependencies=[Depends(require_admin)])
def decide_return(return_id: int, decision: Literal["approved", "rejected"]):
    with get_connection() as conn:
        row = conn.execute(
            "UPDATE return_requests SET status = %s "
            "WHERE id = %s AND status = 'pending' RETURNING id, status",
            (decision, return_id),
        ).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="No pending request with this id")
    return row
class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=2000)
class ChatRequest(BaseModel):
    messages: list[Message] = Field(min_length=1, max_length=20)
@app.post("/chat")
def chat(request: ChatRequest):
    history = [m.model_dump() for m in request.messages]
    try:
        result = agent.invoke({"messages": history})
    except Exception as error:
        print("Agent error:", error)
        raise HTTPException(status_code=503, detail="Assistant is busy, try again.")
    return {"reply": result["messages"][-1].content}

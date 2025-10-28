"""
FastAPI main application - Customer Support Chatbot
"""
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict
from sqlalchemy.orm import Session
import logging
from contextlib import asynccontextmanager

from db import get_db, DatabaseOperations, init_db
from utils import (
    QueryAnalyzer,
    ResponseFormatter,
    ConversationContext,
    log_interaction
)
from config import SUPPORT_EMAIL, ESCALATION_MESSAGE

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Lifespan event handler
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle application startup and shutdown"""
    try:
        logger.info("🚀 Starting application...")

        # Initialize database
        init_db()

        logger.info("✅ Application started successfully!")
        yield
    except Exception as e:
        logger.error(f"❌ Startup failed: {e}")
        raise
    finally:
        logger.info("🛑 Application shutting down...")


# Initialize FastAPI app
app = FastAPI(
    title="E-Commerce Customer Support Chatbot",
    description="Intelligent chatbot with database integration",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory conversation contexts (in production, use Redis)
conversation_contexts: Dict[str, ConversationContext] = {}


# Pydantic models
class ChatRequest(BaseModel):
    message: str
    user_id: Optional[int] = None
    session_id: Optional[str] = "default"
    user_email: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    intent: str
    sources: Optional[List[str]] = []
    requires_escalation: bool = False
    ticket_id: Optional[int] = None
    order_data: Optional[Dict] = None


class OrderStatusRequest(BaseModel):
    order_id: int
    user_id: Optional[int] = None


class EscalationRequest(BaseModel):
    user_id: int
    issue_description: str
    priority: str = "medium"


# Helper functions
def get_or_create_context(session_id: str) -> ConversationContext:
    """Get or create conversation context"""
    if session_id not in conversation_contexts:
        conversation_contexts[session_id] = ConversationContext()
    return conversation_contexts[session_id]


def process_database_query(
        intent: str,
        query: str,
        user_id: Optional[int],
        db: Session
) -> Optional[Dict]:
    """Process database queries based on intent"""

    # Extract order number if present
    order_number = QueryAnalyzer.extract_order_number(query)

    if intent == "order_status" and order_number:
        # Get order status
        order = DatabaseOperations.get_order_by_id(db, int(order_number))
        if order:
            return {
                "type": "order_status",
                "data": order.to_dict(),
                "formatted": ResponseFormatter.format_order_status(order.to_dict())
            }

    elif intent == "order_status" and user_id:
        # Get recent orders for user
        orders = DatabaseOperations.get_recent_orders(db, user_id, limit=5)
        if orders:
            order_dicts = [o.to_dict() for o in orders]
            return {
                "type": "order_list",
                "data": order_dicts,
                "formatted": ResponseFormatter.format_order_list(order_dicts)
            }

    return None


def generate_chatbot_response(
        query: str,
        intent: str,
        db_result: Optional[Dict],
        context: ConversationContext,
        db: Session
) -> ChatResponse:
    """Generate complete chatbot response using database data"""

    # Check if clarification is needed
    needs_clarification, clarification_msg = QueryAnalyzer.requires_clarification(query)
    if needs_clarification:
        context.add_message("user", query)
        context.add_message("assistant", clarification_msg)
        return ChatResponse(
            response=clarification_msg,
            intent=intent,
            requires_escalation=False
        )

    # If we have database results, format and return
    if db_result:
        response_text = db_result["formatted"]
        context.add_message("user", query)
        context.add_message("assistant", response_text)

        return ChatResponse(
            response=response_text,
            intent=intent,
            sources=["database"],
            requires_escalation=False,
            order_data=db_result.get("data")
        )

    # Simple rule-based responses for common queries
    query_lower = query.lower()

    if "shipping" in query_lower or "delivery" in query_lower:
        response_text = "We offer standard shipping (5-7 days), expedited (2-3 days), and express (1-2 days). Free shipping on orders over $50. You can track your order through your account or the tracking link in your email."
    elif "return" in query_lower or "refund" in query_lower:
        response_text = "You can return most items within 30 days of delivery for a full refund. Items must be in original condition. We provide prepaid return labels for orders over $50."
    elif "help" in query_lower or "support" in query_lower:
        response_text = "I'm here to help! You can ask me about order status, shipping, returns, or any other questions. If I can't assist you, I'll escalate to our support team."
    else:
        # Default response for unrecognized queries
        response_text = "I understand you're asking about: " + query + ". Let me check our knowledge base for more information. For specific account or order issues, please provide more details or contact our support team at support@example.com."

        # Check if response is insufficient (requires escalation)
        insufficient_indicators = [
            "i don't have",
            "i cannot",
            "i'm not sure",
            "contact support",
            "unable to assist"
        ]

        requires_escalation = any(
            indicator in response_text.lower()
            for indicator in insufficient_indicators
        )

    context.add_message("user", query)
    context.add_message("assistant", response_text)

    return ChatResponse(
        response=response_text,
        intent=intent,
        sources=["knowledge_base"],
        requires_escalation=requires_escalation
    )


# API Endpoints
@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "online",
        "service": "E-Commerce Customer Support Chatbot",
        "version": "1.0.0"
    }


@app.post("/chat", response_model=ChatResponse)
async def chat(
        request: ChatRequest,
        db: Session = Depends(get_db)
):
    """
    Main chat endpoint - processes user messages and returns responses
    """
    try:
        # Get conversation context
        context = get_or_create_context(request.session_id)

        # Store user info if provided
        if request.user_id:
            context.set_user_data("user_id", request.user_id)
        if request.user_email:
            context.set_user_data("user_email", request.user_email)

        # Analyze query intent
        intent = QueryAnalyzer.detect_intent(request.message)
        logger.info(f"Detected intent: {intent} for query: {request.message}")

        # Try database query first
        db_result = process_database_query(
            intent,
            request.message,
            request.user_id,
            db
        )

        # Generate response
        response = generate_chatbot_response(
            query=request.message,
            intent=intent,
            db_result=db_result,
            context=context,
            db=db
        )

        # Log interaction
        log_interaction(request.message, response.response, intent)

        return response

    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/get_order_status")
async def get_order_status(
        request: OrderStatusRequest,
        db: Session = Depends(get_db)
):
    """
    Get order status by order ID
    """
    try:
        order = DatabaseOperations.get_order_by_id(db, request.order_id)

        if not order:
            raise HTTPException(status_code=404, detail="Order not found")

        return {
            "success": True,
            "order": order.to_dict(),
            "formatted": ResponseFormatter.format_order_status(order.to_dict())
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting order status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/escalate")
async def escalate(
        request: EscalationRequest,
        db: Session = Depends(get_db)
):
    """
    Escalate issue to human support (creates a ticket)
    """
    try:
        # Create support ticket
        ticket = DatabaseOperations.create_ticket(
            db=db,
            user_id=request.user_id,
            issue_description=request.issue_description,
            priority=request.priority
        )

        response_message = ResponseFormatter.create_escalation_response(
            ticket.ticket_id,
            SUPPORT_EMAIL
        )

        return {
            "success": True,
            "ticket_id": ticket.ticket_id,
            "message": response_message,
            "ticket": ticket.to_dict()
        }

    except Exception as e:
        logger.error(f"Error creating escalation ticket: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/user/{user_id}/orders")
async def get_user_orders(
        user_id: int,
        limit: int = 10,
        db: Session = Depends(get_db)
):
    """
    Get all orders for a specific user
    """
    try:
        orders = DatabaseOperations.get_user_orders(db, user_id)

        return {
            "success": True,
            "user_id": user_id,
            "order_count": len(orders),
            "orders": [order.to_dict() for order in orders[:limit]]
        }

    except Exception as e:
        logger.error(f"Error getting user orders: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/user/{user_id}/tickets")
async def get_user_tickets(
        user_id: int,
        db: Session = Depends(get_db)
):
    """
    Get all support tickets for a specific user
    """
    try:
        tickets = DatabaseOperations.get_user_tickets(db, user_id)

        return {
            "success": True,
            "user_id": user_id,
            "ticket_count": len(tickets),
            "tickets": [ticket.to_dict() for ticket in tickets]
        }

    except Exception as e:
        logger.error(f"Error getting user tickets: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/context/clear")
async def clear_context(session_id: str = "default"):
    """Clear conversation context for a session"""
    if session_id in conversation_contexts:
        conversation_contexts[session_id].clear()
        return {"success": True, "message": "Context cleared"}
    return {"success": False, "message": "Session not found"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)

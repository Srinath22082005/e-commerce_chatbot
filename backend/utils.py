"""
Utility functions for chatbot operations
"""
import re
import logging
from typing import Dict, Optional, List, Tuple
from datetime import datetime
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class QueryAnalyzer:
    """Analyzes user queries to determine intent and extract entities"""

    # Intent patterns
    INTENT_PATTERNS = {
        "order_status": [
            r"where.*order",
            r"track.*order",
            r"order.*status",
            r"order.*location",
            r"when.*arrive",
            r"delivery.*date"
        ],
        "return_request": [
            r"return.*item",
            r"refund",
            r"send.*back",
            r"return.*policy",
            r"how.*return"
        ],
        "shipping_info": [
            r"shipping.*option",
            r"delivery.*option",
            r"how.*long.*ship",
            r"shipping.*cost",
            r"change.*address"
        ],
        "account_info": [
            r"my.*account",
            r"profile",
            r"update.*email",
            r"change.*password"
        ],
        "product_inquiry": [
            r"product.*available",
            r"stock",
            r"price.*of",
            r"tell.*about.*product"
        ],
        "general_help": [
            r"help",
            r"support",
            r"assistance"
        ]
    }

    @classmethod
    def detect_intent(cls, query: str) -> str:
        """Detect the intent of a user query"""
        query_lower = query.lower()

        for intent, patterns in cls.INTENT_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, query_lower):
                    return intent

        return "general"

    @staticmethod
    def extract_order_number(query: str) -> Optional[str]:
        """Extract order number from query"""
        # Look for patterns like #12345, order 12345, order#12345
        patterns = [
            r"#(\d+)",
            r"order\s*#?\s*(\d+)",
            r"\b(\d{4,})\b"  # Any 4+ digit number
        ]

        for pattern in patterns:
            match = re.search(pattern, query, re.IGNORECASE)
            if match:
                return match.group(1)

        return None

    @staticmethod
    def extract_email(query: str) -> Optional[str]:
        """Extract email from query"""
        pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        match = re.search(pattern, query)
        return match.group(0) if match else None

    @staticmethod
    def requires_clarification(query: str) -> Tuple[bool, Optional[str]]:
        """Check if query needs clarification"""
        query_lower = query.lower()

        # Check for vague order queries without order number
        if any(word in query_lower for word in ["order", "delivery", "track"]):
            if not QueryAnalyzer.extract_order_number(query):
                return True, "Could you please provide your order number?"

        # Check for vague return queries
        if any(word in query_lower for word in ["return", "refund"]):
            if not any(word in query_lower for word in ["order", "#", "item", "product"]):
                return True, "Which item would you like to return? Please provide the order number or item name."

        return False, None


class ResponseFormatter:
    """Formats responses for better user experience"""

    @staticmethod
    def format_order_status(order_data: Dict) -> str:
        """Format order status information"""
        status_messages = {
            "pending": "Your order is being processed",
            "shipped": "Your order has been shipped",
            "delivered": "Your order has been delivered",
            "cancelled": "Your order has been cancelled"
        }

        status = order_data.get("status", "unknown")
        order_id = order_data.get("order_id")
        tracking = order_data.get("tracking_number")
        estimated_delivery = order_data.get("estimated_delivery")

        response = f"**Order #{order_id}**\n\n"
        response += f"Status: {status_messages.get(status, status)}\n"

        if tracking:
            response += f"Tracking Number: {tracking}\n"

        if estimated_delivery:
            response += f"Estimated Delivery: {estimated_delivery}\n"

        if status == "shipped":
            response += "\n📦 Your package is on its way!"
        elif status == "delivered":
            response += "\n✅ Your order has been delivered. We hope you enjoy your purchase!"

        return response

    @staticmethod
    def format_order_list(orders: List[Dict]) -> str:
        """Format a list of orders"""
        if not orders:
            return "You don't have any orders yet."

        response = "**Your Recent Orders:**\n\n"
        for order in orders[:5]:  # Show max 5 recent orders
            response += f"• Order #{order['order_id']} - {order['status']} "
            if order.get('created_at'):
                response += f"(Ordered: {order['created_at'][:10]})"
            response += "\n"

        return response

    @staticmethod
    def create_escalation_response(ticket_id: int, support_email: str) -> str:
        """Create escalation response"""
        return (
            f"I've created a support ticket (#{ticket_id}) for you. "
            f"Our customer support team will reach out shortly.\n\n"
            f"You can also contact us directly at: {support_email}"
        )


class ConversationContext:
    """Manages conversation context and history"""

    def __init__(self, max_history: int = 5):
        self.history: List[Dict] = []
        self.max_history = max_history
        self.user_data: Dict = {}

    def add_message(self, role: str, content: str):
        """Add message to conversation history"""
        self.history.append({
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat()
        })

        # Keep only last N messages
        if len(self.history) > self.max_history * 2:  # *2 for user+assistant pairs
            self.history = self.history[-self.max_history * 2:]

    def get_context(self) -> str:
        """Get conversation context as a string"""
        if not self.history:
            return ""

        context = "Previous conversation:\n"
        for msg in self.history[-6:]:  # Last 3 exchanges
            role = msg["role"].capitalize()
            context += f"{role}: {msg['content']}\n"

        return context

    def set_user_data(self, key: str, value):
        """Store user data in context"""
        self.user_data[key] = value

    def get_user_data(self, key: str, default=None):
        """Retrieve user data from context"""
        return self.user_data.get(key, default)

    def clear(self):
        """Clear conversation history"""
        self.history = []
        self.user_data = {}


def extract_json_from_items(items_str: str) -> List[Dict]:
    """Safely extract JSON from items string"""
    try:
        return json.loads(items_str)
    except:
        # Fallback: treat as simple string
        return [{"name": items_str, "quantity": 1}]


def log_interaction(user_query: str, bot_response: str, intent: str):
    """Log user interactions for analytics"""
    logger.info(
        f"Interaction - Intent: {intent} | "
        f"Query: {user_query[:50]}... | "
        f"Response: {bot_response[:50]}..."
    )
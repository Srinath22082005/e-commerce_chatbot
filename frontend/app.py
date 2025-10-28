"""
Streamlit Frontend for E-Commerce Chatbot
"""
import streamlit as st
import requests
import json
from datetime import datetime
from typing import List, Dict

# Configuration
API_BASE_URL = "http://localhost:8000"

# Page configuration
st.set_page_config(
    page_title="E-Commerce Support Chat",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .user-message {
        background-color: #e3f2fd;
        margin-left: 2rem;
    }
    .bot-message {
        background-color: #f5f5f5;
        margin-right: 2rem;
    }
    .intent-badge {
        display: inline-block;
        padding: 0.25rem 0.5rem;
        border-radius: 0.25rem;
        font-size: 0.8rem;
        font-weight: bold;
        margin-left: 0.5rem;
    }
    .sidebar-info {
        background-color: #f0f0f0;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'session_id' not in st.session_state:
    st.session_state.session_id = f"session_{datetime.now().strftime('%Y%m%d%H%M%S')}"
if 'user_id' not in st.session_state:
    st.session_state.user_id = None
if 'user_email' not in st.session_state:
    st.session_state.user_email = None


def send_message(message: str, user_id: int = None, user_email: str = None) -> Dict:
    """Send message to chatbot API"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/chat",
            json={
                "message": message,
                "user_id": user_id,
                "session_id": st.session_state.session_id,
                "user_email": user_email
            },
            timeout=30
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error connecting to chatbot: {e}")
        return None


def get_user_orders(user_id: int) -> List[Dict]:
    """Get user orders from API"""
    try:
        response = requests.get(
            f"{API_BASE_URL}/user/{user_id}/orders",
            timeout=10
        )
        response.raise_for_status()
        return response.json().get('orders', [])
    except:
        return []


def create_escalation(user_id: int, issue_description: str) -> Dict:
    """Create escalation ticket"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/escalate",
            json={
                "user_id": user_id,
                "issue_description": issue_description,
                "priority": "high"
            },
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    except:
        return None


def clear_conversation():
    """Clear conversation history"""
    try:
        requests.post(
            f"{API_BASE_URL}/context/clear",
            params={"session_id": st.session_state.session_id},
            timeout=5
        )
    except:
        pass

    st.session_state.messages = []
    st.rerun()


def display_message(role: str, content: str, intent: str = None, sources: List[str] = None):
    """Display a chat message"""
    if role == "user":
        st.markdown(f"""
        <div class="chat-message user-message">
            <strong>You:</strong> {content}
        </div>
        """, unsafe_allow_html=True)
    else:
        intent_badge = ""
        if intent:
            intent_color = {
                "order_status": "#4caf50",
                "return_request": "#ff9800",
                "shipping_info": "#2196f3",
                "general": "#9e9e9e"
            }.get(intent, "#9e9e9e")

            intent_badge = f'<span class="intent-badge" style="background-color: {intent_color}; color: white;">{intent.replace("_", " ").title()}</span>'

        sources_text = ""
        if sources and len(sources) > 0:
            sources_text = f"<br><small>📚 Sources: {', '.join(sources)}</small>"

        st.markdown(f"""
        <div class="chat-message bot-message">
            <strong>🤖 Support Bot:</strong>{intent_badge}<br>
            {content}
            {sources_text}
        </div>
        """, unsafe_allow_html=True)


# Sidebar
with st.sidebar:
    st.markdown("### 👤 User Information")

    # User ID input
    user_id_input = st.number_input(
        "User ID (optional)",
        min_value=1,
        max_value=1000,
        value=st.session_state.user_id if st.session_state.user_id else 1,
        help="Enter your user ID to access order history"
    )

    # Email input
    email_input = st.text_input(
        "Email (optional)",
        value=st.session_state.user_email if st.session_state.user_email else "",
        help="Enter your email for personalized support"
    )

    if st.button("Set User Info"):
        st.session_state.user_id = user_id_input
        st.session_state.user_email = email_input
        st.success("User info updated!")

    st.markdown("---")

    # Quick actions
    st.markdown("### ⚡ Quick Actions")

    if st.button("🗑️ Clear Conversation"):
        clear_conversation()

    if st.session_state.user_id:
        if st.button("📦 View My Orders"):
            orders = get_user_orders(st.session_state.user_id)
            if orders:
                st.markdown("### Your Recent Orders")
                for order in orders[:3]:
                    with st.expander(f"Order #{order['order_id']} - {order['status']}"):
                        st.write(f"**Status:** {order['status']}")
                        st.write(f"**Total:** {order.get('total_amount', 'N/A')}")
                        st.write(f"**Date:** {order.get('created_at', 'N/A')[:10]}")
            else:
                st.info("No orders found")

    st.markdown("---")

    # Example queries
    st.markdown("### 💡 Example Queries")
    example_queries = [
        "Where is my order #2?",
        "How do I return an item?",
        "What are the shipping options?",
        "I need help with order #1",
        "Change shipping address"
    ]

    for query in example_queries:
        if st.button(query, key=f"example_{query}"):
            # Add to messages
            st.session_state.messages.append({
                "role": "user",
                "content": query,
                "timestamp": datetime.now()
            })

            # Send to API
            response = send_message(
                query,
                st.session_state.user_id,
                st.session_state.user_email
            )

            if response:
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": response.get("response", ""),
                    "intent": response.get("intent"),
                    "sources": response.get("sources", []),
                    "timestamp": datetime.now()
                })

            st.rerun()

    st.markdown("---")
    st.markdown("""
    <div class="sidebar-info">
        <strong>ℹ️ About</strong><br>
        This is an intelligent customer support chatbot with:
        <ul>
            <li>RAG-powered responses</li>
            <li>Real-time database queries</li>
            <li>Multi-turn conversations</li>
            <li>Human escalation</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

# Main content
st.markdown('<h1 class="main-header">🛍️ E-Commerce Customer Support</h1>', unsafe_allow_html=True)

# Display chat messages
chat_container = st.container()
with chat_container:
    if len(st.session_state.messages) == 0:
        st.info("👋 Welcome! How can I help you today? Ask me about orders, shipping, returns, or any other questions.")
    else:
        for message in st.session_state.messages:
            display_message(
                message["role"],
                message["content"],
                message.get("intent"),
                message.get("sources")
            )

# Chat input
st.markdown("---")
user_input = st.chat_input("Type your message here...")

if user_input:
    # Add user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input,
        "timestamp": datetime.now()
    })

    # Send to API
    with st.spinner("🤔 Thinking..."):
        response = send_message(
            user_input,
            st.session_state.user_id,
            st.session_state.user_email
        )

    if response:
        # Add bot response
        st.session_state.messages.append({
            "role": "assistant",
            "content": response.get("response", ""),
            "intent": response.get("intent"),
            "sources": response.get("sources", []),
            "timestamp": datetime.now()
        })

        # Check if escalation is needed
        if response.get("requires_escalation") and st.session_state.user_id:
            if st.button("🆘 Escalate to Human Support"):
                result = create_escalation(
                    st.session_state.user_id,
                    user_input
                )
                if result:
                    st.success(f"✅ Ticket created: #{result['ticket_id']}")

    st.rerun()

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; font-size: 0.9rem;">
    <p>Powered by RAG + FastAPI + Streamlit | Session ID: {}</p>
</div>
""".format(st.session_state.session_id), unsafe_allow_html=True)
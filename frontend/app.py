import streamlit as st
import requests
import json
from datetime import datetime
import time

# Configure Streamlit page
st.set_page_config(
    page_title="ShopAssist AI",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API Configuration
API_BASE_URL = "http://localhost:8000"

# Custom CSS for better UI with dark text
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #2E86AB;
        margin-bottom: 2rem;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
        border-left: 4px solid #2E86AB;
        color: #333333;
    }
    .user-message {
        background-color: #E8F4FD;
        border-left-color: #2E86AB;
        color: #333333;
    }
    .bot-message {
        background-color: #F0F8F0;
        border-left-color: #4CAF50;
        color: #333333;
    }
    .agent-info {
        background-color: #FFF3E0;
        padding: 0.5rem;
        border-radius: 5px;
        margin: 0.5rem 0;
        border-left: 3px solid #FF9800;
        color: #333333;
    }
    .error-message {
        background-color: #FFEBEE;
        border-left-color: #F44336;
        color: #333333;
    }
    .success-message {
        background-color: #E8F5E8;
        border-left-color: #4CAF50;
        color: #333333;
    }
    .stTextInput > div > div > input {
        color: #333333 !important;
    }
    .stTextInput > div > div > input::placeholder {
        color: #666666 !important;
    }
    .stMarkdown {
        color: #333333 !important;
    }
    .stSelectbox > div > div > select {
        color: #333333 !important;
    }
    .stButton > button {
        color: #333333 !important;
    }
</style>
""", unsafe_allow_html=True)

def call_api(endpoint, method="GET", data=None):
    """Make API calls to the backend"""
    try:
        url = f"{API_BASE_URL}{endpoint}"
        if method == "GET":
            response = requests.get(url)
        elif method == "POST":
            response = requests.post(url, json=data)
        
        if response.status_code == 200:
            return response.json()
        else:
            return {"error": f"API Error: {response.status_code} - {response.text}"}
    except requests.exceptions.ConnectionError:
        return {"error": "Cannot connect to the API. Please make sure the backend is running."}
    except Exception as e:
        return {"error": f"Error calling API: {str(e)}"}

def display_chat_message(message, is_user=False, agent=None):
    """Display a chat message with proper styling"""
    if is_user:
        st.markdown(f"""
        <div class="chat-message user-message">
            <strong>You:</strong> {message}
        </div>
        """, unsafe_allow_html=True)
    else:
        agent_info = f"<div class='agent-info'><strong>Agent:</strong> {agent}</div>" if agent else ""
        st.markdown(f"""
        <div class="chat-message bot-message">
            {agent_info}
            {message}
        </div>
        """, unsafe_allow_html=True)

def display_recommendations(recommendations):
    """Display product recommendations in a nice format"""
    if isinstance(recommendations, dict) and "error" not in recommendations:
        st.markdown("### 🛍️ Product Recommendations")
        
        if "primary_recommendations" in recommendations and recommendations["primary_recommendations"]:
            st.markdown("#### Primary Recommendations")
            for rec in recommendations["primary_recommendations"]:
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.markdown(f"**{rec['name']}** - {rec['reason']}")
                with col2:
                    st.markdown(f"**PKR {rec['price']:.2f}**")
                st.markdown("---")
        
        if "accessory_recommendations" in recommendations and recommendations["accessory_recommendations"]:
            st.markdown("#### Accessory Recommendations")
            for rec in recommendations["accessory_recommendations"]:
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.markdown(f"**{rec['name']}** - {rec['reason']}")
                with col2:
                    st.markdown(f"**PKR {rec['price']:.2f}**")
                st.markdown("---")
        
        if "summary" in recommendations:
            st.markdown(f"**Summary:** {recommendations['summary']}")
    else:
        st.error(f"Error displaying recommendations: {recommendations}")

def display_tracking_info(tracking_info):
    """Display order tracking information in sentence form"""
    if isinstance(tracking_info, dict) and "error" not in tracking_info:
        st.markdown("### 📦 Order Tracking Information")
        
        # Main order details
        order_id = tracking_info.get('order_id', 'N/A')
        status = tracking_info.get('status', 'N/A')
        status_desc = tracking_info.get('status_description', 'N/A')
        
        st.markdown(f"**Order {order_id}** is currently **{status}**. {status_desc}")
        
        # Estimated delivery
        est_delivery = tracking_info.get('estimated_delivery', 'N/A')
        st.markdown(f"**Estimated delivery:** {est_delivery}")
        
        # Tracking number
        tracking_num = tracking_info.get('shipping_info', {}).get('tracking_number', 'N/A')
        carrier = tracking_info.get('shipping_info', {}).get('carrier', 'N/A')
        st.markdown(f"**Tracking number:** {tracking_num} (via {carrier})")
        
        # Order summary
        if "order_summary" in tracking_info:
            order_summary = tracking_info["order_summary"]
            st.markdown("#### Order Details")
            
            if "items" in order_summary and order_summary["items"]:
                st.markdown("**Items in your order:**")
                for item in order_summary["items"][:3]:  # Show first 3 items
                    product_name = item.get("product_name", "Unknown Product")
                    quantity = item.get("quantity", 1)
                    price = item.get("price", "N/A")
                    st.markdown(f"• {product_name} x {quantity} - {price}")
            
            total_amount = order_summary.get("total_amount", "N/A")
            st.markdown(f"**Total amount:** {total_amount}")
            
            shipping_address = order_summary.get("shipping_address", "N/A")
            st.markdown(f"**Shipping address:** {shipping_address}")
        
        # Tracking events
        if "tracking_events" in tracking_info and tracking_info["tracking_events"]:
            st.markdown("#### Order Timeline")
            for event in tracking_info["tracking_events"]:
                status_icon = "✅" if event.get("status") == "completed" else "⏳"
                date = event.get('date', 'N/A')
                time = event.get('time', 'N/A')
                location = event.get('location', 'N/A')
                description = event.get('description', 'N/A')
                st.markdown(f"{status_icon} **{date} {time}** at {location} - {description}")
        
        # Next steps
        if "next_steps" in tracking_info:
            st.markdown(f"**Next steps:** {tracking_info['next_steps']}")
    else:
        st.error(f"Error displaying tracking info: {tracking_info}")

def display_payment_info(payment_info):
    """Display payment verification information"""
    if isinstance(payment_info, dict) and "error" not in payment_info:
        st.markdown("### 💳 Payment Verification")
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"**Payment ID:** {payment_info.get('payment_id', 'N/A')}")
            st.markdown(f"**Order ID:** {payment_info.get('order_id', 'N/A')}")
        with col2:
            st.markdown(f"**Amount:** PKR {payment_info.get('amount', 0):.2f}")
            st.markdown(f"**Status:** {payment_info.get('status', 'N/A')}")
        
        st.markdown(f"**Payment Method:** {payment_info.get('payment_method', 'N/A')}")
        st.markdown(f"**Transaction ID:** {payment_info.get('transaction_id', 'N/A')}")
        st.markdown(f"**Verification Status:** {payment_info.get('verification_status', 'N/A')}")
        
        if "next_steps" in payment_info:
            st.markdown(f"**Next Steps:** {payment_info['next_steps']}")
    else:
        st.error(f"Error displaying payment info: {payment_info}")

def display_return_info(return_info):
    """Display return eligibility information"""
    if isinstance(return_info, dict) and "error" not in return_info:
        st.markdown("### 🔄 Return Information")
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"**Order ID:** {return_info.get('order_id', 'N/A')}")
            st.markdown(f"**Eligible:** {'✅ Yes' if return_info.get('eligible', False) else '❌ No'}")
        with col2:
            st.markdown(f"**Return Window:** {return_info.get('return_window', 'N/A')}")
        
        if "eligible_items" in return_info and return_info["eligible_items"]:
            st.markdown("#### Eligible Items")
            for item in return_info["eligible_items"]:
                st.markdown(f"**{item.get('product_name', 'N/A')}** - {item.get('return_reason', 'N/A')}")
        
        if "return_conditions" in return_info:
            st.markdown("#### Return Conditions")
            for condition in return_info["return_conditions"]:
                st.markdown(f"• {condition}")
        
        if "return_process" in return_info:
            st.markdown("#### Return Process")
            for i, step in enumerate(return_info["return_process"], 1):
                st.markdown(f"{i}. {step}")
    else:
        st.error(f"Error displaying return info: {return_info}")

def main():
    # Header
    st.markdown('<div class="main-header">🛍️ ShopAssist AI</div>', unsafe_allow_html=True)
    st.markdown("### Your Intelligent E-Commerce Assistant")
    
    # Sidebar
    with st.sidebar:
        st.markdown("## 🤖 Agent Capabilities")
        
        # Get agent capabilities - FIXED ENDPOINT
        capabilities = call_api("/agents/capabilities")
        if "error" not in capabilities:
            for agent, info in capabilities.items():
                with st.expander(f"**{agent.replace('_', ' ').title()}**"):
                    st.markdown(f"*{info}*")
        else:
            st.error("Cannot load agent capabilities")
        
        st.markdown("---")
        
        # Quick actions
        st.markdown("## 🚀 Quick Actions")
        if st.button("Track Order (ORD-001)"):
            st.session_state.quick_action = "Track my order ORD-001"
        if st.button("Get Laptop Recommendations"):
            st.session_state.quick_action = "I need a laptop for work"
        if st.button("Check Payment Status"):
            st.session_state.quick_action = "Check payment for order ORD-001"
        if st.button("Return Information"):
            st.session_state.quick_action = "Can I return order ORD-001?"
    
    # Main chat interface
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown("### 💬 Chat with ShopAssist AI")
        
        # Initialize session state
        if "messages" not in st.session_state:
            st.session_state.messages = []
        if "last_query" not in st.session_state:
            st.session_state.last_query = ""
        
        # Display chat history
        for message in st.session_state.messages:
            if message["role"] == "user":
                display_chat_message(message["content"], is_user=True)
            else:
                display_chat_message(message["content"], agent=message.get("agent"))
        
        # Handle quick actions
        if "quick_action" in st.session_state and st.session_state.quick_action:
            user_input = st.session_state.quick_action
            del st.session_state.quick_action
        else:
            # Chat input
            user_input = st.text_input(
                "Type your message here...",
                key="user_input",
                placeholder="Ask about products, track orders, check payments, or get help with returns..."
            )
        
        # Only process if there's new input and it's different from last query
        if user_input and user_input != st.session_state.last_query:
            # Add user message to history
            st.session_state.messages.append({"role": "user", "content": user_input})
            st.session_state.last_query = user_input
            
            # Call API
            with st.spinner("Thinking..."):
                response = call_api("/chat", method="POST", data={"message": user_input})
            
            if "error" not in response:
                # Get response data and type
                response_type = response.get("type", "")
                response_data = response.get("response", {})
                agent_name = response.get("agent", "unknown")
                
                # Add bot response to history
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": response_data,
                    "agent": agent_name
                })
                
                # Display the response based on type - FIXED LOGIC
                if response_type == "recommendations":
                    display_recommendations(response_data)
                elif response_type == "tracking":
                    display_tracking_info(response_data)
                elif response_type == "payment_status":
                    display_payment_info(response_data)
                elif response_type == "return_policy":
                    display_return_info(response_data)
                else:
                    # For direct responses or unknown types, show as regular message
                    if isinstance(response_data, dict):
                        # If it's a dict but not handled above, show as JSON
                        st.json(response_data)
                    else:
                        display_chat_message(response_data, agent=agent_name)
            else:
                st.error(f"Error: {response['error']}")
            
            # Rerun to refresh the interface
            st.rerun()
    
    with col2:
        st.markdown("### 📊 System Status")
        
        # Check API health
        health = call_api("/health")
        if "error" not in health:
            st.success("✅ API Connected")
        else:
            st.error("❌ API Disconnected")
        
        st.markdown("---")
        
        # Quick stats
        st.markdown("### 📈 Quick Stats")
        st.metric("Total Messages", len(st.session_state.messages))
        st.metric("Active Agents", 5)
        st.metric("API Status", "Online" if "error" not in health else "Offline")
        
        st.markdown("---")
        
        # Clear chat button
        if st.button("🗑️ Clear Chat"):
            st.session_state.messages = []
            st.session_state.last_query = ""
            st.rerun()

if __name__ == "__main__":
    main()

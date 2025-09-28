import streamlit as st
import requests
import json
import os
from datetime import datetime
import time

# Configure Streamlit page
st.set_page_config(
    page_title="ShopAssist AI",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API Configuration - Use environment variable for deployment
API_BASE_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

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
        margin: 0.5rem 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .user-message {
        background-color: #e3f2fd;
        margin-left: 20%;
        text-align: right;
    }
    .bot-message {
        background-color: #f5f5f5;
        margin-right: 20%;
    }
    .agent-badge {
        display: inline-block;
        background-color: #4CAF50;
        color: white;
        padding: 0.2rem 0.5rem;
        border-radius: 15px;
        font-size: 0.8rem;
        margin-bottom: 0.5rem;
    }
    .status-indicator {
        display: inline-block;
        width: 10px;
        height: 10px;
        border-radius: 50%;
        margin-right: 0.5rem;
    }
    .status-online {
        background-color: #4CAF50;
    }
    .status-offline {
        background-color: #f44336;
    }
    .quick-action-btn {
        width: 100%;
        margin: 0.2rem 0;
        padding: 0.5rem;
        border-radius: 5px;
        border: 1px solid #ddd;
        background-color: #f9f9f9;
        cursor: pointer;
    }
    .quick-action-btn:hover {
        background-color: #e9e9e9;
    }
    .product-card {
        border: 1px solid #ddd;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
        background-color: #fafafa;
    }
    .order-status {
        background-color: #e8f5e8;
        border-left: 4px solid #4CAF50;
        padding: 1rem;
        margin: 0.5rem 0;
    }
    .error-message {
        background-color: #ffebee;
        border-left: 4px solid #f44336;
        padding: 1rem;
        margin: 0.5rem 0;
        color: #c62828;
    }
    .stTextInput > div > div > input {
        color: #333333 !important;
    }
    .stMarkdown {
        color: #333333 !important;
    }
    .stText {
        color: #333333 !important;
    }
    h1, h2, h3, h4, h5, h6, p, div {
        color: #333333 !important;
    }
</style>
""", unsafe_allow_html=True)

def call_api(endpoint, method="GET", data=None):
    """Make API call to backend"""
    try:
        url = f"{API_BASE_URL}{endpoint}"
        if method == "GET":
            response = requests.get(url, timeout=10)
        elif method == "POST":
            response = requests.post(url, json=data, timeout=10)
        
        if response.status_code == 200:
            return response.json()
        else:
            return {"error": f"API Error: {response.status_code}"}
    except requests.exceptions.RequestException as e:
        return {"error": f"Cannot connect to the API. Please make sure the backend is running. Error: {str(e)}"}

def display_chat_message(message, is_user=False, agent=None):
    """Display chat message with proper styling"""
    if is_user:
        st.markdown(f"""
        <div class="chat-message user-message">
            <strong>You:</strong> {message}
        </div>
        """, unsafe_allow_html=True)
    else:
        agent_name = agent.replace('_', ' ').title() if agent else "Agent"
        st.markdown(f"""
        <div class="chat-message bot-message">
            <span class="agent-badge">{agent_name}</span><br>
            {message}
        </div>
        """, unsafe_allow_html=True)

def display_product_recommendations(recommendations):
    """Display product recommendations in a nice format"""
    st.markdown("### 🛍️ Product Recommendations")
    
    if recommendations.get("primary_recommendations"):
        st.markdown("#### Primary Recommendations")
        for product in recommendations["primary_recommendations"]:
            with st.container():
                st.markdown(f"""
                <div class="product-card">
                    <h4>{product['name']}</h4>
                    <p><strong>Price:</strong> PKR {product['price']:.2f}</p>
                    <p><strong>Product ID:</strong> {product['product_id']}</p>
                    <p><em>{product['reason']}</em></p>
                </div>
                """, unsafe_allow_html=True)
    
    if recommendations.get("accessory_recommendations"):
        st.markdown("#### Accessory Recommendations")
        for product in recommendations["accessory_recommendations"]:
            with st.container():
                st.markdown(f"""
                <div class="product-card">
                    <h4>{product['name']}</h4>
                    <p><strong>Price:</strong> PKR {product['price']:.2f}</p>
                    <p><strong>Product ID:</strong> {product['product_id']}</p>
                    <p><em>{product['reason']}</em></p>
                </div>
                """, unsafe_allow_html=True)
    
    if recommendations.get("summary"):
        st.info(recommendations["summary"])

def display_order_tracking_info(order_info):
    """Display order tracking information in a structured format"""
    st.markdown("### 📦 Order Tracking Information")
    
    if order_info.get("order_id"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown(f"**Order ID:** {order_info['order_id']}")
            st.markdown(f"**Status:** {order_info.get('status_description', order_info.get('status', 'N/A'))}")
            st.markdown(f"**Estimated Delivery:** {order_info.get('estimated_delivery', 'N/A')}")
        
        with col2:
            if order_info.get("shipping_info"):
                st.markdown("**Shipping Details:**")
                st.markdown(f"- **Carrier:** {order_info['shipping_info'].get('carrier', 'N/A')}")
                st.markdown(f"- **Tracking Number:** {order_info['shipping_info'].get('tracking_number', 'N/A')}")
        
        # Tracking Events
        if order_info.get("tracking_events"):
            st.markdown("#### 📍 Tracking Events")
            for event in order_info["tracking_events"]:
                status_icon = "✅" if event.get('status') == 'completed' else "⏳"
                st.markdown(f"""
                {status_icon} **{event.get('date', 'N/A')} {event.get('time', 'N/A')}**
                - **Location:** {event.get('location', 'N/A')}
                - **Description:** {event.get('description', 'N/A')}
                """)
        
        # Order Summary
        if order_info.get("order_summary") and order_info["order_summary"].get("items"):
            st.markdown("#### 📋 Order Summary")
            for item in order_info["order_summary"]["items"]:
                st.markdown(f"- **{item.get('product_name', 'N/A')}** (Qty: {item.get('quantity', 'N/A')}) - {item.get('price', 'N/A')}")
            
            st.markdown(f"**Total Amount:** {order_info['order_summary'].get('total_amount', 'N/A')}")
            st.markdown(f"**Shipping Address:** {order_info['order_summary'].get('shipping_address', 'N/A')}")
        
        if order_info.get("next_steps"):
            st.info(f"**Next Steps:** {order_info['next_steps']}")
    else:
        st.error(order_info.get('message', 'Order information not available.'))

def display_payment_status(payment_info):
    """Display payment verification information"""
    st.markdown("### 💳 Payment Verification")
    
    if payment_info.get("payment_id"):
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"**Payment ID:** {payment_info['payment_id']}")
            st.markdown(f"**Status:** {payment_info.get('status', 'N/A')}")
        with col2:
            st.markdown(f"**Amount:** {payment_info.get('amount', 'N/A')}")
            st.markdown(f"**Currency:** {payment_info.get('currency', 'N/A')}")
    else:
        st.error(payment_info.get('message', 'Payment information not available.'))

def display_return_policy(return_info):
    """Display return policy information"""
    st.markdown("### 🔄 Return Policy")
    
    eligibility = return_info.get('eligibility', 'Unknown')
    policy = return_info.get('policy', 'No policy information available.')
    
    if eligibility == "Eligible":
        st.success(f"**Eligibility:** {eligibility}")
    elif eligibility == "Not Eligible":
        st.error(f"**Eligibility:** {eligibility}")
    else:
        st.warning(f"**Eligibility:** {eligibility}")
    
    st.info(f"**Policy:** {policy}")

def main():
    """Main application function"""
    st.markdown('<h1 class="main-header">🛍️ ShopAssist AI</h1>', unsafe_allow_html=True)
    st.markdown("### Your Intelligent E-commerce Assistant")
    
    # Initialize session state
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "last_query" not in st.session_state:
        st.session_state.last_query = ""
    
    # Sidebar
    with st.sidebar:
        st.markdown("### 🚀 Quick Actions")
        
        if st.button("🛍️ Recommend Products", key="btn_recommend"):
            st.session_state.user_input = "I want to buy something"
            st.rerun()
        
        if st.button("📦 Track Order", key="btn_track"):
            st.session_state.user_input = "Track my order ORD-001"
            st.rerun()
        
        if st.button("💳 Verify Payment", key="btn_payment"):
            st.session_state.user_input = "Verify payment ID PAY-001"
            st.rerun()
        
        if st.button("🔄 Check Return Policy", key="btn_return"):
            st.session_state.user_input = "Can I return an item?"
            st.rerun()
        
        st.markdown("---")
        st.markdown("### 📊 System Status")
        
        # Check API health
        health = call_api("/health")
        if "error" not in health:
            st.markdown('<span class="status-indicator status-online"></span>API Connected', unsafe_allow_html=True)
        else:
            st.markdown('<span class="status-indicator status-offline"></span>API Disconnected', unsafe_allow_html=True)
        
        # Agent capabilities
        st.markdown("### 🤖 Agent Capabilities")
        capabilities = call_api("/agents/capabilities")
        if "error" not in capabilities:
            for agent, details in capabilities.items():
                with st.expander(f"{agent.replace('_', ' ').title()}"):
                    st.write(details['description'])
                    for cap in details['capabilities']:
                        st.write(f"• {cap}")
        else:
            st.error("Error loading agent capabilities.")
    
    # Main chat interface
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown("### 💬 Chat with ShopAssist AI")
        
        # Display chat history
        for chat in st.session_state.chat_history:
            display_chat_message(chat["message"], is_user=chat["is_user"], agent=chat.get("agent"))
            
            # Display specialized content based on response type
            if not chat["is_user"]:
                response_type = chat.get("type")
                response_content = chat["message"]
                
                if response_type == "recommendations":
                    display_product_recommendations(response_content)
                elif response_type == "tracking":
                    display_order_tracking_info(response_content)
                elif response_type == "payment_status":
                    display_payment_status(response_content)
                elif response_type == "return_policy":
                    display_return_policy(response_content)
                elif response_type == "error":
                    st.error(f"Error: {response_content.get('error', 'An unknown error occurred.')}")
        
        # Chat input
        user_input = st.chat_input("Type your message here...", key="user_input")
        
        if user_input and user_input != st.session_state.last_query:
            st.session_state.last_query = user_input
            st.session_state.chat_history.append({"message": user_input, "is_user": True})
            
            # Call backend API
            response = call_api("/chat", method="POST", data={"message": user_input})
            
            if "error" not in response:
                st.session_state.chat_history.append({
                    "message": response["response"],
                    "is_user": False,
                    "agent": response.get("agent"),
                    "type": response.get("type")
                })
            else:
                st.session_state.chat_history.append({
                    "message": response["error"],
                    "is_user": False,
                    "agent": response.get("agent", "customer_support"),
                    "type": "error"
                })
            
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
        
        st.markdown("### 🤖 Agent Capabilities")
        capabilities = call_api("/agents/capabilities")
        if "error" not in capabilities:
            for agent, details in capabilities.items():
                st.markdown(f"**{agent.replace('_', ' ').title()}:**")
                st.write(details['description'])
                for cap in details['capabilities']:
                    st.write(f"• {cap}")
        else:
            st.error("Error loading agent capabilities.")

if __name__ == "__main__":
    main()

from crewai import Agent
from agents.gemini_config import generate_response
import sqlite3

class CustomerSupportAgent:
    def __init__(self):
        self.agent = Agent(
            role="Customer Support Representative",
            goal="Provide excellent customer support and route queries to appropriate agents",
            backstory="""You are a friendly and knowledgeable customer support representative 
            for ShopAssist AI, an e-commerce platform. You help customers with their questions, 
            route complex queries to specialized agents, and ensure customer satisfaction.""",
            verbose=True,
            allow_delegation=True
        )
    
    def handle_query(self, user_query, context=None):
        """Handle customer support queries and route to appropriate agents"""
        
        # Analyze the query to determine the best response
        analysis_prompt = f"""
        Analyze this customer query and determine the best response approach:
        
        Query: "{user_query}"
        Context: {context or "No additional context"}
        
        Determine if this query is about:
        1. General support/FAQ
        2. Product recommendations
        3. Order tracking
        4. Payment issues
        5. Returns/exchanges
        
        Respond with a JSON format:
        {{
            "query_type": "one of the above categories",
            "confidence": "high/medium/low",
            "response_needed": "immediate/routed",
            "suggested_agent": "product_recommendation/order_tracking/payment_verification/return_agent"
        }}
        """
        
        analysis = generate_response(analysis_prompt)
        
        # Generate appropriate response based on analysis
        if "product" in user_query.lower() or "recommend" in user_query.lower():
            return self._handle_product_query(user_query)
        elif "order" in user_query.lower() or "track" in user_query.lower():
            return self._handle_order_query(user_query)
        elif "payment" in user_query.lower() or "pay" in user_query.lower():
            return self._handle_payment_query(user_query)
        elif "return" in user_query.lower() or "exchange" in user_query.lower():
            return self._handle_return_query(user_query)
        else:
            return self._handle_general_query(user_query)
    
    def _handle_general_query(self, query):
        """Handle general customer support queries"""
        prompt = f"""
        You are a helpful customer support representative. Respond to this customer query:
        
        Query: "{query}"
        
        Provide a helpful, friendly response. If you need more information to help them,
        ask clarifying questions. Keep responses concise but informative.
        """
        return generate_response(prompt)
    
    def _handle_product_query(self, query):
        """Route product-related queries to recommendation agent"""
        return {
            "message": "I'll connect you with our product recommendation specialist to help you find the perfect products!",
            "route_to": "product_recommendation",
            "original_query": query
        }
    
    def _handle_order_query(self, query):
        """Route order-related queries to tracking agent"""
        return {
            "message": "I'll help you track your order. Let me connect you with our order tracking system.",
            "route_to": "order_tracking",
            "original_query": query
        }
    
    def _handle_payment_query(self, query):
        """Route payment-related queries to payment agent"""
        return {
            "message": "I'll connect you with our payment verification specialist to resolve any payment issues.",
            "route_to": "payment_verification",
            "original_query": query
        }
    
    def _handle_return_query(self, query):
        """Route return-related queries to return agent"""
        return {
            "message": "I'll help you with your return or exchange request. Let me connect you with our returns specialist.",
            "route_to": "return_agent",
            "original_query": query
        }

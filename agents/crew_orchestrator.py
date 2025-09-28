from crewai import Crew, Process
from agents.customer_support_agent import CustomerSupportAgent
from agents.product_recommendation_agent import ProductRecommendationAgent
from agents.order_tracking_agent import OrderTrackingAgent
from agents.payment_verification_agent import PaymentVerificationAgent
from agents.return_agent import ReturnAgent
import json

class ShopAssistCrew:
    def __init__(self):
        """Initialize the ShopAssist AI crew with all agents"""
        self.customer_support = CustomerSupportAgent()
        self.product_recommendation = ProductRecommendationAgent()
        self.order_tracking = OrderTrackingAgent()
        self.payment_verification = PaymentVerificationAgent()
        self.return_agent = ReturnAgent()
        
        # Create the crew
        self.crew = Crew(
            agents=[
                self.customer_support.agent,
                self.product_recommendation.agent,
                self.order_tracking.agent,
                self.payment_verification.agent,
                self.return_agent.agent
            ],
            process=Process.sequential,
            verbose=True
        )
    
    def process_query(self, user_query, context=None):
        """Process a user query and route to appropriate agents"""
        try:
            # First, let customer support analyze the query
            support_response = self.customer_support.handle_query(user_query, context)
            
            # If it's a routing response, handle it
            if isinstance(support_response, dict) and 'route_to' in support_response:
                return self._route_to_specialist(support_response, user_query, context)
            else:
                # Direct response from customer support
                return {
                    "agent": "customer_support",
                    "response": support_response,
                    "type": "direct_response"
                }
                
        except Exception as e:
            return {
                "error": f"Error processing query: {str(e)}",
                "agent": "system",
                "response": "I apologize, but I encountered an error. Please try again or contact support."
            }
    
    def _route_to_specialist(self, routing_info, user_query, context):
        """Route query to the appropriate specialist agent"""
        route_to = routing_info.get('route_to')
        original_query = routing_info.get('original_query', user_query)
        
        try:
            if route_to == "product_recommendation":
                recommendations = self.product_recommendation.get_recommendations(original_query, context)
                return {
                    "agent": "product_recommendation",
                    "response": recommendations,
                    "type": "recommendations",
                    "routing_message": routing_info.get('message', '')
                }
            
            elif route_to == "order_tracking":
                # Extract order ID from query if possible
                order_id = self._extract_order_id(original_query)
                if order_id:
                    tracking_info = self.order_tracking.track_order(order_id)
                    return {
                        "agent": "order_tracking",
                        "response": tracking_info,
                        "type": "tracking",
                        "routing_message": routing_info.get('message', '')
                    }
                else:
                    return {
                        "agent": "order_tracking",
                        "response": {
                            "error": "Please provide your order ID to track your order",
                            "example": "Please provide your order ID (e.g., ORD-001) to track your order"
                        },
                        "type": "tracking",
                        "routing_message": routing_info.get('message', '')
                    }
            
            elif route_to == "payment_verification":
                # Extract payment identifiers from query
                payment_info = self._extract_payment_info(original_query)
                verification = self.payment_verification.verify_payment(**payment_info)
                return {
                    "agent": "payment_verification",
                    "response": verification,
                    "type": "payment",
                    "routing_message": routing_info.get('message', '')
                }
            
            elif route_to == "return_agent":
                # Extract order ID for return processing
                order_id = self._extract_order_id(original_query)
                if order_id:
                    eligibility = self.return_agent.check_return_eligibility(order_id)
                    return {
                        "agent": "return_agent",
                        "response": eligibility,
                        "type": "return",
                        "routing_message": routing_info.get('message', '')
                    }
                else:
                    return {
                        "agent": "return_agent",
                        "response": {
                            "error": "Please provide your order ID to check return eligibility",
                            "example": "Please provide your order ID (e.g., ORD-001) to check return eligibility"
                        },
                        "type": "return",
                        "routing_message": routing_info.get('message', '')
                    }
            
            else:
                return {
                    "agent": "customer_support",
                    "response": "I'm not sure how to help with that. Please try rephrasing your question.",
                    "type": "error"
                }
                
        except Exception as e:
            return {
                "error": f"Error routing to {route_to}: {str(e)}",
                "agent": route_to,
                "response": "I apologize, but I encountered an error. Please try again or contact support."
            }
    
    def _extract_order_id(self, query):
        """Extract order ID from query text"""
        import re
        # Look for patterns like ORD-001, Order 123, etc.
        patterns = [
            r'ORD-\d+',
            r'order\s+(\w+)',
            r'order\s+id\s+(\w+)',
            r'#(\w+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, query, re.IGNORECASE)
            if match:
                return match.group(1) if match.groups() else match.group(0)
        
        return None
    
    def _extract_payment_info(self, query):
        """Extract payment information from query text"""
        import re
        
        payment_info = {}
        
        # Look for order ID
        order_id = self._extract_order_id(query)
        if order_id:
            payment_info['order_id'] = order_id
        
        # Look for payment ID
        payment_match = re.search(r'PAY-(\w+)', query, re.IGNORECASE)
        if payment_match:
            payment_info['payment_id'] = f"PAY-{payment_match.group(1)}"
        
        # Look for transaction ID
        txn_match = re.search(r'TXN-(\w+)', query, re.IGNORECASE)
        if txn_match:
            payment_info['transaction_id'] = f"TXN-{txn_match.group(1)}"
        
        return payment_info
    
    def get_agent_capabilities(self):
        """Get information about what each agent can do"""
        return {
            "customer_support": {
                "description": "Handles general queries and routes to specialists",
                "capabilities": [
                    "General customer support",
                    "FAQ responses",
                    "Query routing",
                    "Basic troubleshooting"
                ]
            },
            "product_recommendation": {
                "description": "Provides product recommendations and suggestions",
                "capabilities": [
                    "Product recommendations",
                    "Accessory suggestions",
                    "Alternative options",
                    "Price comparisons"
                ]
            },
            "order_tracking": {
                "description": "Tracks orders and provides shipping information",
                "capabilities": [
                    "Order status tracking",
                    "Shipping updates",
                    "Delivery estimates",
                    "Tracking number lookup"
                ]
            },
            "payment_verification": {
                "description": "Handles payment verification and issues",
                "capabilities": [
                    "Payment status verification",
                    "Refund processing",
                    "Payment method information",
                    "Transaction details"
                ]
            },
            "return_agent": {
                "description": "Manages returns, exchanges, and refunds",
                "capabilities": [
                    "Return eligibility checks",
                    "Return process initiation",
                    "Exchange options",
                    "Refund processing"
                ]
            }
        }

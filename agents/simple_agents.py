"""
Simplified multi-agent system without CrewAI
"""

from agents.gemini_config import generate_response
import sqlite3
import json
import re
from datetime import datetime, timedelta
import random
import string

class SimpleCustomerSupportAgent:
    def __init__(self):
        self.role = "Customer Support Representative"
    
    def handle_query(self, user_query, context=None):
        """Handle customer support queries and route to appropriate agents"""
        
        # Simple keyword-based routing
        query_lower = user_query.lower()
        
        if any(keyword in query_lower for keyword in ["product", "recommend", "laptop", "accessory", "buy", "purchase", "want", "need"]):
            return {
                "message": "I'll connect you with our product recommendation specialist to help you find the perfect products!",
                "route_to": "product_recommendation",
                "original_query": user_query
            }
        elif any(keyword in query_lower for keyword in ["order", "track", "shipping", "delivery", "status"]):
            return {
                "message": "I'll help you track your order. Let me connect you with our order tracking system.",
                "route_to": "order_tracking",
                "original_query": user_query
            }
        elif any(keyword in query_lower for keyword in ["payment", "pay", "refund", "billing", "charge"]):
            return {
                "message": "I'll connect you with our payment verification specialist to resolve any payment issues.",
                "route_to": "payment_verification",
                "original_query": user_query
            }
        elif any(keyword in query_lower for keyword in ["return", "exchange", "refund", "send back"]):
            return {
                "message": "I'll help you with your return or exchange request. Let me connect you with our returns specialist.",
                "route_to": "return_agent",
                "original_query": user_query
            }
        else:
            # Generate a general response using Gemini
            prompt = f"""
            You are a helpful customer support representative for ShopAssist AI, an e-commerce platform.
            Respond to this customer query in a friendly and helpful way:
            
            Query: "{user_query}"
            
            Provide a helpful response and ask if they need help with products, orders, payments, or returns.
            """
            response = generate_response(prompt)
            return response

class SimpleProductRecommendationAgent:
    def __init__(self):
        self.role = "Product Recommendation Specialist"
        self.db_path = "shopassist.db"
    
    def get_recommendations(self, query, context=None):
        """Get product recommendations based on customer query"""
        
        # Get products from database
        products = self._get_products_from_db()
        
        # For general "buy" queries, show popular products
        if query.lower().strip() in ["i wanna buy", "i want to buy", "buy", "purchase"]:
            return self._get_popular_products(products)
        
        # Generate recommendations using Gemini
        prompt = f"""
        You are a product recommendation specialist. Based on this customer query and available products,
        provide personalized recommendations.
        
        Customer Query: "{query}"
        Context: {context or "No additional context"}
        
        Available Products:
        {json.dumps(products, indent=2)}
        
        Provide recommendations in this JSON format:
        {{
            "primary_recommendations": [
                {{
                    "product_id": 1,
                    "name": "Product Name",
                    "reason": "Why this product is recommended",
                    "price": 99.99
                }}
            ],
            "accessory_recommendations": [
                {{
                    "product_id": 2,
                    "name": "Accessory Name",
                    "reason": "Why this accessory complements the main product",
                    "price": 29.99
                }}
            ],
            "summary": "Brief summary of recommendations"
        }}
        
        Focus on products that match the customer's needs and suggest complementary accessories.
        Use Pakistani Rupees (PKR) for currency.
        """
        
        response = generate_response(prompt)
        
        try:
            recommendations = json.loads(response)
            return recommendations
        except json.JSONDecodeError:
            # Fallback to simple recommendations
            return self._get_fallback_recommendations(query, products)
    
    def _get_popular_products(self, products):
        """Get popular products for general buy queries"""
        # Show top products from different categories
        popular = []
        categories_seen = set()
        
        for product in products:
            if product['category'] not in categories_seen and len(popular) < 6:
                popular.append({
                    "product_id": product['id'],
                    "name": product['name'],
                    "price": product['price'],
                    "reason": f"Popular {product['category'].lower()} option"
                })
                categories_seen.add(product['category'])
        
        return {
            "primary_recommendations": popular[:3],
            "accessory_recommendations": popular[3:6] if len(popular) > 3 else [],
            "summary": f"Here are our most popular products across different categories!"
        }
    
    def _get_products_from_db(self):
        """Get all products from the database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, name, category, price, description, stock_quantity
            FROM products
            ORDER BY category, name
        """)
        
        products = []
        for row in cursor.fetchall():
            products.append({
                "id": row[0],
                "name": row[1],
                "category": row[2],
                "price": row[3],
                "description": row[4],
                "stock_quantity": row[5]
            })
        
        conn.close()
        return products
    
    def _get_fallback_recommendations(self, query, products):
        """Provide fallback recommendations if AI parsing fails"""
        query_lower = query.lower()
        recommendations = []
        
        # If it's a general buy query, show popular products
        if any(word in query_lower for word in ["buy", "purchase", "want", "need"]):
            return self._get_popular_products(products)
        
        # Otherwise, try to match keywords
        for product in products:
            if any(keyword in query_lower for keyword in product['name'].lower().split()):
                recommendations.append({
                    "product_id": product['id'],
                    "name": product['name'],
                    "price": product['price'],
                    "reason": f"Matches your search for '{query}'"
                })
        
        # If no matches, show popular products
        if not recommendations:
            return self._get_popular_products(products)
        
        return {
            "primary_recommendations": recommendations[:3],
            "accessory_recommendations": [],
            "summary": f"Found {len(recommendations)} products matching your search"
        }

class SimpleOrderTrackingAgent:
    def __init__(self):
        self.role = "Order Tracking Specialist"
        self.db_path = "shopassist.db"
    
    def track_order(self, order_id):
        """Track an order by order ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get order details
        cursor.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,))
        order_data = cursor.fetchone()
        
        if not order_data:
            conn.close()
            return {
                "error": "Order not found",
                "order_id": order_id
            }
        
        # Get order items with product names
        cursor.execute("""
            SELECT oi.*, p.name as product_name
            FROM order_items oi
            LEFT JOIN products p ON oi.product_id = p.id
            WHERE oi.order_id = ?
        """, (order_id,))
        
        order_items_data = cursor.fetchall()
        conn.close()
        
        # Process order items
        order_items = []
        for item in order_items_data:
            if item[2] and item[3] and item[4]:  # product_id, quantity, price exist
                order_items.append({
                    "product_name": item[5] if item[5] else f"Product {item[2]}",
                    "quantity": item[3],
                    "price": f"PKR {item[4]:.2f}"
                })
        
        # Generate clean tracking data
        return self._generate_clean_tracking(order_data, order_items)
    
    def _generate_clean_tracking(self, order_data, order_items):
        """Generate clean tracking information"""
        order_id = order_data[1]
        status = order_data[5] if len(order_data) > 5 else "processing"
        total_amount = order_data[4] if len(order_data) > 4 else 0
        
        status_descriptions = {
            "processing": "Your order is being prepared for shipment",
            "in_transit": "Your order is on its way to you",
            "out_for_delivery": "Your order is out for delivery",
            "delivered": "Your order has been delivered"
        }
        
        # Generate realistic tracking data
        tracking_number = f"SA{order_id.replace('ORD-', '')}"
        estimated_delivery = self._get_estimated_delivery(status)
        
        return {
            "order_id": order_id,
            "status": status,
            "status_description": status_descriptions.get(status, "Order status unknown"),
            "estimated_delivery": estimated_delivery,
            "tracking_events": self._generate_tracking_events(status),
            "shipping_info": {
                "carrier": "ShopAssist Express",
                "tracking_number": tracking_number,
                "estimated_delivery": estimated_delivery
            },
            "order_summary": {
                "items": order_items[:3] if order_items else [{"product_name": "Sample Product", "quantity": 1, "price": "PKR 99.99"}],
                "total_amount": f"PKR {total_amount:.2f}",
                "shipping_address": "123 Main Street, Karachi, Pakistan"
            },
            "next_steps": self._get_next_steps(status)
        }
    
    def _get_estimated_delivery(self, status):
        """Get estimated delivery date based on status"""
        base_date = datetime.now()
        
        if status == "processing":
            return (base_date + timedelta(days=2)).strftime("%Y-%m-%d")
        elif status == "in_transit":
            return (base_date + timedelta(days=1)).strftime("%Y-%m-%d")
        elif status == "out_for_delivery":
            return base_date.strftime("%Y-%m-%d")
        elif status == "delivered":
            return (base_date - timedelta(days=1)).strftime("%Y-%m-%d")
        else:
            return (base_date + timedelta(days=3)).strftime("%Y-%m-%d")
    
    def _generate_tracking_events(self, status):
        """Generate tracking events based on order status"""
        events = []
        base_date = datetime.now()
        
        # Order placed
        events.append({
            "date": (base_date - timedelta(days=3)).strftime("%Y-%m-%d"),
            "time": "10:30 AM",
            "location": "ShopAssist Warehouse",
            "description": "Order received and confirmed",
            "status": "completed"
        })
        
        if status in ["processing", "in_transit", "out_for_delivery", "delivered"]:
            events.append({
                "date": (base_date - timedelta(days=2)).strftime("%Y-%m-%d"),
                "time": "2:15 PM",
                "location": "ShopAssist Warehouse",
                "description": "Order processed and packed",
                "status": "completed"
            })
        
        if status in ["in_transit", "out_for_delivery", "delivered"]:
            events.append({
                "date": (base_date - timedelta(days=1)).strftime("%Y-%m-%d"),
                "time": "8:45 AM",
                "location": "Distribution Center",
                "description": "Order shipped and in transit",
                "status": "completed"
            })
        
        if status in ["out_for_delivery", "delivered"]:
            events.append({
                "date": base_date.strftime("%Y-%m-%d"),
                "time": "6:00 AM",
                "location": "Local Delivery Hub",
                "description": "Out for delivery",
                "status": "in_progress" if status == "out_for_delivery" else "completed"
            })
        
        if status == "delivered":
            events.append({
                "date": base_date.strftime("%Y-%m-%d"),
                "time": "2:30 PM",
                "location": "Customer Address",
                "description": "Package delivered successfully",
                "status": "completed"
            })
        
        return events
    
    def _get_next_steps(self, status):
        """Get next steps based on order status"""
        if status == "processing":
            return "Your order will be shipped within 1-2 business days. You'll receive a tracking number via email."
        elif status == "in_transit":
            return "Your order is on its way! You can track its progress using the tracking number provided."
        elif status == "out_for_delivery":
            return "Your order is out for delivery today. Please ensure someone is available to receive the package."
        elif status == "delivered":
            return "Your order has been delivered. Please check your package and contact us if you have any issues."
        else:
            return "We're processing your order. You'll receive updates via email."

class SimplePaymentVerificationAgent:
    def __init__(self):
        self.role = "Payment Verification Specialist"
        self.db_path = "shopassist.db"
    
    def verify_payment(self, order_id=None, payment_id=None, transaction_id=None):
        """Verify payment status for an order"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Build query based on provided parameters
        query = """
            SELECT p.*, o.customer_name, o.customer_email, o.total_amount, o.status as order_status
            FROM payments p
            JOIN orders o ON p.order_id = o.order_id
            WHERE 1=1
        """
        params = []
        
        if order_id:
            query += " AND p.order_id = ?"
            params.append(order_id)
        if payment_id:
            query += " AND p.payment_id = ?"
            params.append(payment_id)
        if transaction_id:
            query += " AND p.transaction_id = ?"
            params.append(transaction_id)
        
        cursor.execute(query, params)
        payment_data = cursor.fetchall()
        
        if not payment_data:
            conn.close()
            return {
                "error": "Payment not found",
                "search_criteria": {
                    "order_id": order_id,
                    "payment_id": payment_id,
                    "transaction_id": transaction_id
                }
            }
        
        # Process payment data
        payment_info = payment_data[0]
        
        # Use fallback verification for now
        conn.close()
        return self._generate_fallback_verification(payment_info)
    
    def _generate_fallback_verification(self, payment_info):
        """Generate fallback payment verification"""
        status = payment_info[4]
        status_descriptions = {
            "success": "Payment completed successfully",
            "pending": "Payment is being processed",
            "failed": "Payment failed - please try again",
            "refunded": "Payment has been refunded"
        }
        
        return {
            "payment_id": payment_info[1],
            "order_id": payment_info[2],
            "status": status,
            "status_description": status_descriptions.get(status, "Payment status unknown"),
            "amount": payment_info[3],
            "currency": "PKR",
            "payment_method": payment_info[5],
            "transaction_id": payment_info[6] if payment_info[6] else "N/A",
            "payment_date": payment_info[7],
            "verification_status": "verified" if status == "success" else "pending",
            "next_steps": self._get_payment_next_steps(status)
        }
    
    def _get_payment_next_steps(self, status):
        """Get next steps based on payment status"""
        if status == "success":
            return "Your payment has been processed successfully. Your order will be shipped soon."
        elif status == "pending":
            return "Your payment is being processed. This usually takes a few minutes. You'll receive a confirmation email once processed."
        elif status == "failed":
            return "Your payment could not be processed. Please check your payment details and try again, or contact your bank."
        elif status == "refunded":
            return "Your payment has been refunded. The refund will appear in your account within 3-5 business days."
        else:
            return "Please contact our support team for assistance with your payment."

class SimpleReturnAgent:
    def __init__(self):
        self.role = "Returns and Exchanges Specialist"
        self.db_path = "shopassist.db"
    
    def check_return_eligibility(self, order_id, product_id=None):
        """Check if an order/product is eligible for return"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get order details
        cursor.execute("""
            SELECT o.*, p.name, p.category, oi.quantity, oi.price
            FROM orders o
            LEFT JOIN order_items oi ON o.order_id = oi.order_id
            LEFT JOIN products p ON oi.product_id = p.id
            WHERE o.order_id = ?
        """, (order_id,))
        
        order_data = cursor.fetchall()
        
        if not order_data:
            conn.close()
            return {
                "error": "Order not found",
                "order_id": order_id
            }
        
        order_info = order_data[0]
        order_items = []
        
        for row in order_data:
            if row[7]:  # product name exists
                order_items.append({
                    "product_id": row[8] if len(row) > 8 else None,
                    "product_name": row[7],
                    "category": row[8] if len(row) > 8 else None,
                    "quantity": row[9] if len(row) > 9 else None,
                    "price": row[10] if len(row) > 10 else None
                })
        
        # Check return eligibility
        order_date = datetime.strptime(order_info[6], "%Y-%m-%d %H:%M:%S")
        days_since_order = (datetime.now() - order_date).days
        
        # Use fallback eligibility for now
        conn.close()
        return self._generate_fallback_eligibility(order_info, order_items, days_since_order)
    
    def _generate_fallback_eligibility(self, order_info, order_items, days_since_order):
        """Generate fallback return eligibility check"""
        eligible_items = []
        return_window = "expired"
        
        # Simple eligibility check
        if days_since_order <= 30:
            return_window = f"{30 - days_since_order} days remaining"
            
            for item in order_items:
                if item['category'] in ['Accessories', 'Audio']:
                    eligible_items.append({
                        "product_id": item['product_id'],
                        "product_name": item['product_name'],
                        "return_reason": "Within return window",
                        "return_type": "return"
                    })
                elif item['category'] in ['Laptops', 'Monitors'] and days_since_order <= 14:
                    eligible_items.append({
                        "product_id": item['product_id'],
                        "product_name": item['product_name'],
                        "return_reason": "Within electronics return window",
                        "return_type": "return"
                    })
        
        return {
            "order_id": order_info[1],
            "eligible": len(eligible_items) > 0,
            "return_window": return_window,
            "eligible_items": eligible_items,
            "return_conditions": [
                "Item must be in original packaging",
                "All accessories included",
                "No signs of damage or wear"
            ],
            "return_process": [
                "Step 1: Contact customer support",
                "Step 2: Receive return authorization",
                "Step 3: Package items securely",
                "Step 4: Ship to return address"
            ],
            "refund_timeline": "5-7 business days after receipt"
        }

class SimpleShopAssistCrew:
    def __init__(self):
        """Initialize the simplified ShopAssist AI crew with all agents"""
        self.customer_support = SimpleCustomerSupportAgent()
        self.product_recommendation = SimpleProductRecommendationAgent()
        self.order_tracking = SimpleOrderTrackingAgent()
        self.payment_verification = SimplePaymentVerificationAgent()
        self.return_agent = SimpleReturnAgent()
    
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

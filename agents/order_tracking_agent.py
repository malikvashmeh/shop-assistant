from crewai import Agent
from agents.gemini_config import generate_response
import sqlite3
from datetime import datetime, timedelta
import random

class OrderTrackingAgent:
    def __init__(self):
        self.agent = Agent(
            role="Order Tracking Specialist",
            goal="Provide accurate and up-to-date order tracking information",
            backstory="""You are an expert order tracking specialist who helps customers 
            track their orders and provides detailed shipping information. You have access 
            to real-time order status and can provide estimated delivery times.""",
            verbose=True,
            allow_delegation=False
        )
        self.db_path = "shopassist.db"
    
    def track_order(self, order_id):
        """Track an order by order ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get order details
        cursor.execute("""
            SELECT o.*, p.name, oi.quantity, oi.price
            FROM orders o
            LEFT JOIN order_items oi ON o.order_id = oi.order_id
            LEFT JOIN products p ON oi.product_id = p.id
            WHERE o.order_id = ?
        """, (order_id,))
        
        order_data = cursor.fetchall()
        
        if not order_data:
            return {
                "error": "Order not found",
                "order_id": order_id
            }
        
        # Process order data
        order_info = order_data[0]
        order_items = []
        
        for row in order_data:
            if row[7]:  # product name exists
                order_items.append({
                    "product_name": row[7],
                    "quantity": row[8],
                    "price": row[9]
                })
        
        # Generate tracking status using Gemini
        tracking_prompt = f"""
        Generate a detailed order tracking response for this order:
        
        Order ID: {order_id}
        Customer: {order_info[2]}
        Status: {order_info[4]}
        Total Amount: PKR {order_info[3]:.2f}
        Shipping Address: {order_info[5]}
        Order Items: {order_items}
        Order Date: {order_info[6]}
        
        Provide a comprehensive tracking response in JSON format:
        {{
            "order_id": "{order_id}",
            "status": "{order_info[4]}",
            "status_description": "Human-readable status description",
            "estimated_delivery": "Estimated delivery date",
            "tracking_events": [
                {{
                    "date": "Event date",
                    "time": "Event time",
                    "location": "Event location",
                    "description": "Event description",
                    "status": "Event status"
                }}
            ],
            "shipping_info": {{
                "carrier": "Shipping carrier name",
                "tracking_number": "Generated tracking number",
                "estimated_delivery": "Estimated delivery date"
            }},
            "order_summary": {{
                "items": {order_items},
                "total_amount": {order_info[3]},
                "shipping_address": "{order_info[5]}"
            }},
            "next_steps": "What the customer should expect next",
            "support_contact": "How to contact support if needed"
        }}
        
        Make the response realistic and helpful. Use Pakistani Rupees (PKR) for currency.
        """
        
        response = generate_response(tracking_prompt)
        
        try:
            import json
            tracking_info = json.loads(response)
            conn.close()
            return tracking_info
        except json.JSONDecodeError:
            # Fallback response
            conn.close()
            return self._generate_fallback_tracking(order_info, order_items)
    
    def _generate_fallback_tracking(self, order_info, order_items):
        """Generate fallback tracking information"""
        status = order_info[4]
        status_descriptions = {
            "processing": "Your order is being prepared for shipment",
            "in_transit": "Your order is on its way to you",
            "out_for_delivery": "Your order is out for delivery",
            "delivered": "Your order has been delivered"
        }
        
        return {
            "order_id": order_info[1],
            "status": status,
            "status_description": status_descriptions.get(status, "Order status unknown"),
            "estimated_delivery": self._get_estimated_delivery(status),
            "tracking_events": self._generate_tracking_events(status),
            "shipping_info": {
                "carrier": "ShopAssist Express",
                "tracking_number": f"SA{order_info[1].replace('ORD-', '')}",
                "estimated_delivery": self._get_estimated_delivery(status)
            },
            "order_summary": {
                "items": order_items,
                "total_amount": order_info[3],
                "shipping_address": order_info[5]
            },
            "next_steps": self._get_next_steps(status),
            "support_contact": "Contact us at support@shopassist.ai for any questions"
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

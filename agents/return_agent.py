from crewai import Agent
from agents.gemini_config import generate_response
import sqlite3
from datetime import datetime, timedelta
import random
import string

class ReturnAgent:
    def __init__(self):
        self.agent = Agent(
            role="Returns and Exchanges Specialist",
            goal="Help customers with returns, exchanges, and refunds efficiently",
            backstory="""You are an expert returns and exchanges specialist who helps customers 
            with product returns, exchanges, and refunds. You understand return policies, 
            eligibility criteria, and can process return requests quickly and efficiently.""",
            verbose=True,
            allow_delegation=False
        )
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
        
        # Generate return eligibility response using Gemini
        eligibility_prompt = f"""
        Check return eligibility for this order and provide a detailed response:
        
        Order ID: {order_id}
        Order Date: {order_info[6]}
        Days Since Order: {days_since_order}
        Order Status: {order_info[4]}
        Order Items: {order_items}
        
        Return Policy Rules:
        - Electronics: 14 days return window
        - Accessories: 30 days return window
        - Opened items: Must be in original condition
        - Damaged items: Not eligible for return
        - Custom items: Not eligible for return
        
        Provide response in JSON format:
        {{
            "order_id": "{order_id}",
            "eligible": true/false,
            "return_window": "days remaining or expired",
            "eligible_items": [
                {{
                    "product_id": 1,
                    "product_name": "Product Name",
                    "return_reason": "Why eligible/not eligible",
                    "return_type": "return/exchange/refund"
                }}
            ],
            "return_conditions": [
                "Item must be in original packaging",
                "All accessories included",
                "No signs of damage"
            ],
            "return_process": [
                "Step 1: Contact customer support",
                "Step 2: Receive return authorization",
                "Step 3: Package items securely",
                "Step 4: Ship to return address"
            ],
            "refund_timeline": "5-7 business days after receipt",
            "exchange_options": "Available for same or higher value items"
        }}
        """
        
        response = generate_response(eligibility_prompt)
        
        try:
            import json
            eligibility_info = json.loads(response)
            conn.close()
            return eligibility_info
        except json.JSONDecodeError:
            # Fallback response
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
            "refund_timeline": "5-7 business days after receipt",
            "exchange_options": "Available for same or higher value items"
        }
    
    def initiate_return(self, order_id, items_to_return, reason="Customer request"):
        """Initiate a return process"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Generate return ID
        return_id = f"RET-{''.join(random.choices(string.ascii_uppercase + string.digits, k=8))}"
        
        # Check if order exists
        cursor.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,))
        order_data = cursor.fetchone()
        
        if not order_data:
            conn.close()
            return {
                "error": "Order not found",
                "order_id": order_id
            }
        
        # Create return record (simplified - in real app, you'd have a returns table)
        return_info = {
            "return_id": return_id,
            "order_id": order_id,
            "items": items_to_return,
            "reason": reason,
            "status": "initiated",
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "return_address": "ShopAssist Returns, 123 Return St, Karachi, Pakistan",
            "tracking_number": f"RET{return_id.replace('RET-', '')}",
            "estimated_refund": self._calculate_refund_amount(items_to_return),
            "next_steps": [
                "Package the items securely",
                "Include the return authorization form",
                "Ship to the return address",
                "Track your return using the tracking number"
            ]
        }
        
        conn.close()
        return return_info
    
    def _calculate_refund_amount(self, items_to_return):
        """Calculate refund amount for returned items"""
        total_refund = 0
        for item in items_to_return:
            total_refund += item.get('price', 0) * item.get('quantity', 1)
        return total_refund
    
    def get_return_policies(self):
        """Get return policies and guidelines"""
        return {
            "return_window": {
                "electronics": "14 days from delivery",
                "accessories": "30 days from delivery",
                "clothing": "30 days from delivery"
            },
            "conditions": [
                "Items must be in original condition",
                "Original packaging required",
                "All accessories and documentation included",
                "No signs of damage or excessive wear"
            ],
            "not_eligible": [
                "Custom or personalized items",
                "Items damaged by customer",
                "Items returned after return window",
                "Items without original packaging"
            ],
            "return_methods": [
                "Free return shipping for eligible items",
                "Drop-off at authorized locations",
                "Scheduled pickup service"
            ],
            "refund_timeline": "5-7 business days after receipt",
            "exchange_policy": "Exchanges available for same or higher value items"
        }

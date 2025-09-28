from crewai import Agent
from agents.gemini_config import generate_response
import sqlite3
import random
import string
from datetime import datetime

class PaymentVerificationAgent:
    def __init__(self):
        self.agent = Agent(
            role="Payment Verification Specialist",
            goal="Verify payment status and handle payment-related queries",
            backstory="""You are an expert payment verification specialist who helps customers 
            with payment issues, verifies transaction status, and processes refunds when needed. 
            You have access to payment systems and can provide detailed transaction information.""",
            verbose=True,
            allow_delegation=False
        )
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
        
        # Generate detailed payment verification using Gemini
        verification_prompt = f"""
        Generate a detailed payment verification response for this payment:
        
        Payment ID: {payment_info[1]}
        Order ID: {payment_info[2]}
        Customer: {payment_info[6]}
        Amount: PKR {payment_info[3]:.2f}
        Status: {payment_info[4]}
        Payment Method: {payment_info[5]}
        Transaction ID: {payment_info[6] if payment_info[6] else "Not available"}
        Order Status: {payment_info[8]}
        Payment Date: {payment_info[7]}
        
        Provide a comprehensive payment verification response in JSON format:
        {{
            "payment_id": "{payment_info[1]}",
            "order_id": "{payment_info[2]}",
            "status": "{payment_info[4]}",
            "status_description": "Human-readable status description",
            "amount": {payment_info[3]},
            "currency": "PKR",
            "payment_method": "{payment_info[5]}",
            "transaction_id": "{payment_info[6] if payment_info[6] else 'N/A'}",
            "payment_date": "{payment_info[7]}",
            "verification_status": "verified/pending/failed",
            "refund_eligibility": "eligible/not_eligible/processed",
            "next_steps": "What the customer should do next",
            "support_contact": "How to contact support for payment issues"
        }}
        
        Make the response helpful and use Pakistani Rupees (PKR) for currency.
        """
        
        response = generate_response(verification_prompt)
        
        try:
            import json
            verification_info = json.loads(response)
            conn.close()
            return verification_info
        except json.JSONDecodeError:
            # Fallback response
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
            "refund_eligibility": "eligible" if status == "success" else "not_eligible",
            "next_steps": self._get_payment_next_steps(status),
            "support_contact": "Contact us at payments@shopassist.ai for payment issues"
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
    
    def process_refund(self, order_id, reason="Customer request"):
        """Process a refund for an order"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get payment details
        cursor.execute("""
            SELECT * FROM payments WHERE order_id = ?
        """, (order_id,))
        
        payment_data = cursor.fetchone()
        
        if not payment_data:
            conn.close()
            return {
                "error": "Payment not found for this order",
                "order_id": order_id
            }
        
        if payment_data[4] != "success":
            conn.close()
            return {
                "error": "Cannot refund payment - payment was not successful",
                "current_status": payment_data[4]
            }
        
        # Generate refund ID
        refund_id = f"REF-{''.join(random.choices(string.ascii_uppercase + string.digits, k=8))}"
        
        # Update payment status
        cursor.execute("""
            UPDATE payments 
            SET status = 'refunded' 
            WHERE order_id = ?
        """, (order_id,))
        
        # Create refund record (simplified - in real app, you'd have a refunds table)
        conn.commit()
        conn.close()
        
        return {
            "refund_id": refund_id,
            "order_id": order_id,
            "amount": payment_data[3],
            "currency": "PKR",
            "status": "processed",
            "reason": reason,
            "estimated_processing_time": "3-5 business days",
            "message": "Your refund has been processed successfully"
        }
    
    def get_payment_methods(self):
        """Get available payment methods"""
        return {
            "credit_card": {
                "name": "Credit Card",
                "description": "Visa, Mastercard, American Express",
                "processing_fee": "2.5%",
                "processing_time": "Instant"
            },
            "paypal": {
                "name": "PayPal",
                "description": "Pay with your PayPal account",
                "processing_fee": "3.0%",
                "processing_time": "Instant"
            },
            "bank_transfer": {
                "name": "Bank Transfer",
                "description": "Direct bank transfer",
                "processing_fee": "1.0%",
                "processing_time": "1-2 business days"
            },
            "cash_on_delivery": {
                "name": "Cash on Delivery",
                "description": "Pay when your order arrives",
                "processing_fee": "PKR 50",
                "processing_time": "On delivery"
            }
        }

from crewai import Agent
from agents.gemini_config import generate_response
import sqlite3
import json

class ProductRecommendationAgent:
    def __init__(self):
        self.agent = Agent(
            role="Product Recommendation Specialist",
            goal="Provide accurate and helpful product recommendations based on customer needs",
            backstory="""You are an expert product recommendation specialist with deep knowledge 
            of e-commerce products. You understand customer needs and can suggest the most 
            suitable products, accessories, and complementary items.""",
            verbose=True,
            allow_delegation=False
        )
        self.db_path = "shopassist.db"
    
    def get_recommendations(self, query, context=None):
        """Get product recommendations based on customer query"""
        
        # Get products from database
        products = self._get_products_from_db()
        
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
            "alternative_options": [
                {{
                    "product_id": 3,
                    "name": "Alternative Product",
                    "reason": "Alternative option with different features",
                    "price": 149.99
                }}
            ],
            "summary": "Brief summary of recommendations"
        }}
        
        Focus on:
        1. Products that match the customer's needs
        2. Complementary accessories
        3. Alternative options at different price points
        4. Clear reasoning for each recommendation
        """
        
        response = generate_response(prompt)
        
        try:
            # Try to parse JSON response
            recommendations = json.loads(response)
            return recommendations
        except json.JSONDecodeError:
            # Fallback to text response if JSON parsing fails
            return {
                "error": "Failed to parse recommendations",
                "raw_response": response,
                "fallback_recommendations": self._get_fallback_recommendations(query, products)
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
        # Simple keyword matching fallback
        query_lower = query.lower()
        recommendations = []
        
        for product in products:
            if any(keyword in query_lower for keyword in product['name'].lower().split()):
                recommendations.append({
                    "product_id": product['id'],
                    "name": product['name'],
                    "price": product['price'],
                    "reason": f"Matches your search for '{query}'"
                })
        
        return recommendations[:5]  # Return top 5 matches
    
    def get_similar_products(self, product_id):
        """Get similar products based on a specific product ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get the target product
        cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
        target_product = cursor.fetchone()
        
        if not target_product:
            return {"error": "Product not found"}
        
        # Get products in the same category
        cursor.execute("""
            SELECT id, name, category, price, description, stock_quantity
            FROM products
            WHERE category = ? AND id != ?
            ORDER BY price
        """, (target_product[2], product_id))
        
        similar_products = []
        for row in cursor.fetchall():
            similar_products.append({
                "id": row[0],
                "name": row[1],
                "category": row[2],
                "price": row[3],
                "description": row[4],
                "stock_quantity": row[5]
            })
        
        conn.close()
        
        return {
            "target_product": {
                "id": target_product[0],
                "name": target_product[1],
                "category": target_product[2],
                "price": target_product[3]
            },
            "similar_products": similar_products
        }

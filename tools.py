import json
from crewai.tools import tool

PRODUCTS = {
    "SKU-12345": {
        "name": "Wireless Noise-Canceling Headphones",
        "price": 149.99, "cost": 70.00, "category": "Electronics",
        "features": ["40-hour battery", "Bluetooth 5.3", "ANC", "foldable"],
    },
}

@tool("Product Database Lookup")
def get_product_info(product_id: str) -> str:
    """Get product details (name, price, cost, category, features) by SKU, e.g. 'SKU-12345'."""
    product = PRODUCTS.get(product_id)
    if product:
        return json.dumps(product, indent=2)
    return f"Product {product_id} not found in database"

@tool("Competitor Price Checker")
def check_competitor_prices(product_name: str) -> str:
    """Get competitor prices (store, price, shipping) for a similar product."""
    return json.dumps({
        "competitors": [
            {"store": "Competitor A", "price": 159.99},
            {"store": "Competitor B", "price": 139.99},
            {"store": "Competitor C", "price": 179.99},
        ],
        "lowest_price": 139.99,
    }, indent=2)

@tool("Customer Reviews Fetcher")
def get_customer_reviews(product_id: str) -> str:
    """Get customer reviews (rating, title, text) for a product SKU."""
    return json.dumps([
        {"rating": 5, "text": "Great battery life, lasts all week."},
        {"rating": 4, "text": "Comfortable for long calls, but the mic is weak in wind."},
        {"rating": 2, "text": "The case feels cheap."},
    ], indent=2)

@tool("SEO Keyword Analyzer")
def analyze_seo_keywords(product_category: str) -> str:
    """Get SEO keywords for a product category."""
    return json.dumps({
        "primary_keywords": ["wireless headphones", "noise canceling headphones"],
        "long_tail_keywords": ["headphones for working from home", "all day comfort headphones"],
    }, indent=2)
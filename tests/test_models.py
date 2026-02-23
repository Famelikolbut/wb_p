import pytest
from models.product import Product

def test_product_creation():
    data = {
        "url": "https://example.com",
        "sku": 12345,
        "name": "Test Product",
        "price": 99.99,
        "description": "A description",
        "images": "img1.jpg, img2.jpg",
        "characteristics": "char1: val1",
        "seller_name": "Test Seller",
        "seller_url": "https://seller.com",
        "sizes": "M, L, XL",
        "stock_leftover": 10,
        "rating": 4.8,
        "review_count": 100,
        "country_of_origin": "Россия"
    }
    product = Product(**data)
    
    assert product.url == "https://example.com"
    assert product.sku == 12345
    assert product.price == 99.99
    assert product.rating == 4.8

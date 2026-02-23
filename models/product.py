from pydantic import BaseModel


class Product(BaseModel):
    url: str
    sku: int
    name: str
    price: float
    description: str
    images: str
    characteristics: str
    seller_name: str
    seller_url: str
    sizes: str
    stock_leftover: int
    rating: float
    review_count: int
    country_of_origin: str = ""

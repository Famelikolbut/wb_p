import pandas as pd
from typing import List
import logging
from models.product import Product

logger = logging.getLogger(__name__)


class ExcelExporter:
    def __init__(self, filename: str):
        self.filename = filename

    def export(self, products: List[Product]) -> None:
        if not products:
            logger.warning("No products to export.")
            return

        data = []
        for p in products:
            data.append({
                "Ссылка на товар": p.url,
                "Артикул": p.sku,
                "Название": p.name,
                "Цена": p.price,
                "Описание": p.description,
                "Ссылки на изображения через запятую": p.images,
                "Все характеристики с сохранением их структуры": p.characteristics,
                "Название селлера": p.seller_name,
                "Ссылка на селлера": p.seller_url,
                "Размеры товара через запятую": p.sizes,
                "Остатки по товару (число)": p.stock_leftover,
                "Рейтинг": p.rating,
                "Количество отзывов": p.review_count,
                "Страна производства": p.country_of_origin,
            })

        df = pd.DataFrame(data)
        try:
            df.to_excel(self.filename, index=False)
            logger.info(f"Exported {len(products)} products to {self.filename}")
        except Exception as e:
            logger.error(f"Failed to export to excel: {e}")

    def filter_and_export(self, products: List[Product], filtered_filename: str) -> None:
        filtered_products = [
            p for p in products
            if p.rating >= 4.5 and p.price <= 10000 and "россия" in p.country_of_origin.lower()
        ]
        logger.info(f"Filtered products: {len(filtered_products)} out of {len(products)}")
        ExcelExporter(filtered_filename).export(filtered_products)

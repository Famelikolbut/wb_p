import asyncio
from typing import List, Dict, Any, Optional
import logging
from api.wildberries import MarketApiProvider
from models.product import Product

logger = logging.getLogger(__name__)


class ParserService:
    def __init__(self, api: MarketApiProvider):
        self.api = api

    def _extract_characteristics(self, options: List[Dict[str, Any]]) -> str:
        lines = []
        for group in options:
            group_name = group.get('name', 'Характеристики')
            group_opts = []
            for opt in group.get('options', []):
                name = opt.get('name', '')
                value = opt.get('value', '')
                group_opts.append(f"  {name}: {value}")
            if group_opts:
                lines.append(f"{group_name}:\n" + "\n".join(group_opts))
        return "\n\n".join(lines)

    def _extract_country(self, options: List[Dict[str, Any]]) -> str:
        for group in options:
            for opt in group.get('options', []):
                if opt.get('name', '').lower() == 'страна производства':
                    return opt.get('value', '')
        return ""

    def _calculate_stock(self, sizes: List[Dict[str, Any]], total_quantity: int = 0) -> int:
        total = 0
        for size in sizes:
            for stock in size.get('stocks', []):
                total += stock.get('qty', 0)
        return total if total > 0 else total_quantity

    def _get_size_names(self, sizes: List[Dict[str, Any]]) -> str:
        size_names = [s.get('name', '') for s in sizes if s.get('name')]
        if not size_names:
            size_names = [s.get('origName', '') for s in sizes if s.get('origName')]
        return ", ".join(size_names)

    async def process_product(self, search_item: Dict[str, Any]) -> Optional[Product]:
        try:
            item_id = search_item.get("id", 0)
            if not item_id:
                return None

            price = self.api.extract_price(search_item)
            name = search_item.get("name", "")
            rating = search_item.get("reviewRating", 0.0)
            review_count = search_item.get("feedbacks", 0)
            supplier_id = search_item.get("supplierId", 0)
            fallback_seller_name = self.api.extract_seller_name(search_item)
            sizes = search_item.get("sizes", [])
            pics = search_item.get("pics", 1)

            url = f"https://www.wildberries.ru/catalog/{item_id}/detail.aspx"

            info_task = asyncio.create_task(self.api.get_item_info(item_id))
            seller_task = asyncio.create_task(self.api.get_seller_info(supplier_id, fallback_name=fallback_seller_name))

            info_data, seller_data = await asyncio.gather(info_task, seller_task)

            description = info_data.get("description", "")
            grouped_options = info_data.get("grouped_options", [])
            if not grouped_options and "options" in info_data:
                grouped_options = [{"name": "Характеристики", "options": info_data["options"]}]

            characteristics = self._extract_characteristics(grouped_options)
            country = self._extract_country(grouped_options)

            seller_name = seller_data.get("supplierName", fallback_seller_name)
            seller_url = f"https://www.wildberries.ru/seller/{supplier_id}"

            stock_leftover = self._calculate_stock(sizes, search_item.get("totalQuantity", 0))
            size_list = self._get_size_names(sizes)

            vol = item_id // 100000
            part = item_id // 1000
            host = getattr(self.api, '_get_basket_host')(item_id)

            image_links = []
            for i in range(1, min(pics + 1, 10)):
                img_url = f"https://{host}/vol{vol}/part{part}/{item_id}/images/big/{i}.jpg"
                image_links.append(img_url)

            return Product(
                url=url,
                sku=item_id,
                name=name,
                price=price,
                description=description,
                images=", ".join(image_links),
                characteristics=characteristics,
                seller_name=seller_name,
                seller_url=seller_url,
                sizes=size_list,
                stock_leftover=stock_leftover,
                rating=rating,
                review_count=review_count,
                country_of_origin=country
            )
        except Exception as e:
            logger.error(f"Error processing item {search_item.get('id')}: {e}")
            return None

    async def parse_catalog(self, query: str, max_pages: int) -> List[Product]:
        products = []
        semaphore = asyncio.Semaphore(10)

        async def limited_process(item: Dict[str, Any]) -> Optional[Product]:
            async with semaphore:
                return await self.process_product(item)

        for page in range(1, max_pages + 1):
            logger.info(f"Fetching page {page} for query '{query}'")
            search_items = await self.api.search_items(query, page)
            if not search_items:
                break

            tasks = [limited_process(item) for item in search_items]
            page_products = await asyncio.gather(*tasks)
            products.extend([p for p in page_products if p])
            await asyncio.sleep(5.0)

        return products

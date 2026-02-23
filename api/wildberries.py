from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from core.client import BaseHttpClient
import urllib.parse


class MarketApiProvider(ABC):
    @abstractmethod
    async def search_items(self, query: str, page: int) -> List[Dict[str, Any]]:
        pass

    @abstractmethod
    async def get_item_info(self, item_id: int) -> Dict[str, Any]:
        pass

    @abstractmethod
    async def get_seller_info(self, supplier_id: int, fallback_name: str) -> Dict[str, Any]:
        pass

    @abstractmethod
    def extract_price(self, item: Dict[str, Any]) -> float:
        pass

    @abstractmethod
    def extract_seller_name(self, item: Dict[str, Any]) -> str:
        pass


class WildberriesApi(MarketApiProvider):
    def __init__(self, client: BaseHttpClient):
        self.client = client

    async def search_items(self, query: str, page: int = 1) -> List[Dict[str, Any]]:
        encoded_query = urllib.parse.quote(query)
        url = (
            f"https://search.wb.ru/exactmatch/ru/common/v5/search"
            f"?ab_testing=false&appType=1&curr=rub&dest=-1257786"
            f"&query={encoded_query}&resultset=catalog&sort=popular&page={page}"
        )
        data = await self.client.get(url)
        if data:
            if "data" in data and "products" in data["data"]:
                return data["data"]["products"]
            elif "products" in data:
                return data["products"]
        return []

    def _get_basket_host(self, item_id: int) -> str:
        vol = item_id // 100000
        if 0 <= vol <= 143: return "basket-01.wbbasket.ru"
        if 144 <= vol <= 287: return "basket-02.wbbasket.ru"
        if 288 <= vol <= 431: return "basket-03.wbbasket.ru"
        if 432 <= vol <= 719: return "basket-04.wbbasket.ru"
        if 720 <= vol <= 1007: return "basket-05.wbbasket.ru"
        if 1008 <= vol <= 1061: return "basket-06.wbbasket.ru"
        if 1062 <= vol <= 1115: return "basket-07.wbbasket.ru"
        if 1116 <= vol <= 1169: return "basket-08.wbbasket.ru"
        if 1170 <= vol <= 1313: return "basket-09.wbbasket.ru"
        if 1314 <= vol <= 1601: return "basket-10.wbbasket.ru"
        if 1602 <= vol <= 1655: return "basket-11.wbbasket.ru"
        if 1656 <= vol <= 1919: return "basket-12.wbbasket.ru"
        if 1920 <= vol <= 2045: return "basket-13.wbbasket.ru"
        if 2046 <= vol <= 2189: return "basket-14.wbbasket.ru"
        if 2190 <= vol <= 2405: return "basket-15.wbbasket.ru"
        if 2406 <= vol <= 2621: return "basket-16.wbbasket.ru"
        if 2622 <= vol <= 2837: return "basket-17.wbbasket.ru"
        if 2838 <= vol <= 3053: return "basket-18.wbbasket.ru"
        if 3054 <= vol <= 3269: return "basket-19.wbbasket.ru"
        if 3270 <= vol <= 3485: return "basket-20.wbbasket.ru"
        if 3486 <= vol <= 3701: return "basket-21.wbbasket.ru"
        if 3702 <= vol <= 3917: return "basket-22.wbbasket.ru"
        if 3918 <= vol <= 4133: return "basket-23.wbbasket.ru"
        if 4134 <= vol <= 4349: return "basket-24.wbbasket.ru"
        if 4350 <= vol <= 4565: return "basket-25.wbbasket.ru"
        return "basket-26.wbbasket.ru"

    async def get_item_info(self, item_id: int) -> Dict[str, Any]:
        vol = item_id // 100000
        part = item_id // 1000
        host = self._get_basket_host(item_id)
        url = f"https://{host}/vol{vol}/part{part}/{item_id}/info/ru/card.json"
        info = await self.client.get(url)
        return info if info else {}

    def extract_price(self, item: Dict[str, Any]) -> float:
        sizes = item.get("sizes", [])
        for size in sizes:
            price_obj = size.get("price", {})
            product_price = price_obj.get("product", 0)
            if product_price and product_price > 0:
                return product_price / 100.0
        price_u = item.get("salePriceU") or item.get("priceU") or 0
        return price_u / 100.0

    def extract_seller_name(self, item: Dict[str, Any]) -> str:
        return item.get("supplier") or item.get("brand") or "Неизвестно"

    async def get_seller_info(self, supplier_id: int, fallback_name: str = "") -> Dict[str, Any]:
        return {"supplierName": fallback_name}

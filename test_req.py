"""
Финальный end-to-end тест парсера.
"""
import asyncio
import json
from core.client import AioHttpClient
from api.wildberries import WildberriesApi
from services.parser import ParserService


async def main():
    client = AioHttpClient(retries=3)
    api = WildberriesApi(client)
    parser = ParserService(api)

    print("=== Полный цикл: поиск + карточка + парсинг ===\n")
    products = await parser.parse_catalog("пальто", max_pages=1)

    if not products:
        print("❌ Нет результатов")
        await client.close()
        return

    print(f"✅ Получено товаров: {len(products)}\n")
    p = products[0]
    print(f"  Название:    {p.name}")
    print(f"  SKU:         {p.sku}")
    print(f"  Цена:        {p.price:.0f}₽")
    print(f"  Рейтинг:     {p.rating} ({p.review_count} отзывов)")
    print(f"  Продавец:    {p.seller_name}")
    print(f"  Страна:      {p.country_of_origin or '—'}")
    print(f"  Остаток:     {p.stock_leftover} шт.")
    print(f"  Размеры:     {p.sizes or '—'}")
    print(f"  URL:         {p.url}")
    print(f"  Описание:    {p.description[:120]}..." if p.description else "  Описание:    —")
    print(f"  Фото:        {p.images[:80]}..." if p.images else "  Фото:        —")
    print(f"  Характер-ки: {p.characteristics[:150]}..." if p.characteristics else "  Характер-ки: —")

    await client.close()


if __name__ == "__main__":
    asyncio.run(main())

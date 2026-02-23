import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from services.parser import ParserService
from models.product import Product


@pytest.fixture
def mock_api():
    api = MagicMock()
    api.get_item_info = AsyncMock()
    api.get_seller_info = AsyncMock()
    api.search_items = AsyncMock()
    api.extract_price = MagicMock(return_value=5000.0)
    api.extract_seller_name = MagicMock(return_value="BrandX")
    api._get_basket_host = MagicMock(return_value="basket-01.wbbasket.ru")
    return api


@pytest.fixture
def parser(mock_api):
    return ParserService(api=mock_api)


def test_extract_characteristics(parser):
    options = [
        {"name": "Group1", "options": [{"name": "opt1", "value": "val1"}]}
    ]
    res = parser._extract_characteristics(options)
    assert "Group1:\n  opt1: val1" in res


def test_extract_country_of_origin(parser):
    options = [
        {"name": "Group1", "options": [{"name": "Страна производства", "value": "Россия"}]}
    ]
    assert parser._extract_country(options) == "Россия"


def test_calculate_stock_from_stocks(parser):
    sizes = [
        {"stocks": [{"qty": 10}, {"qty": 5}]},
        {"stocks": [{"qty": 2}]},
    ]
    assert parser._calculate_stock(sizes) == 17


def test_calculate_stock_fallback(parser):
    sizes = [{"stocks": []}]
    assert parser._calculate_stock(sizes, total_quantity=42) == 42


def test_get_size_names(parser):
    sizes = [{"name": "42"}, {"name": "44"}]
    assert parser._get_size_names(sizes) == "42, 44"


def test_get_size_names_origname_fallback(parser):
    sizes = [{"origName": "XL"}, {"origName": "XXL"}]
    assert parser._get_size_names(sizes) == "XL, XXL"


@pytest.mark.asyncio
async def test_process_product(parser, mock_api):
    search_item = {
        "id": 123456,
        "name": "Test Coat",
        "reviewRating": 4.8,
        "feedbacks": 100,
        "supplierId": 999,
        "sizes": [{"name": "M", "stocks": [{"qty": 5}]}],
        "pics": 2,
        "brand": "BrandX",
        "totalQuantity": 5,
    }

    mock_api.get_item_info.return_value = {
        "description": "Good coat",
        "grouped_options": [
            {"name": "Общие", "options": [{"name": "Страна производства", "value": "Россия"}]}
        ],
    }
    mock_api.get_seller_info.return_value = {"supplierName": "Cool Store"}

    product = await parser.process_product(search_item)

    assert product is not None
    assert product.sku == 123456
    assert product.price == 5000.0
    assert product.name == "Test Coat"
    assert product.rating == 4.8
    assert product.review_count == 100
    assert product.description == "Good coat"
    assert product.seller_name == "Cool Store"
    assert product.country_of_origin == "Россия"
    assert product.stock_leftover == 5
    assert product.sizes == "M"
    assert "basket-01.wbbasket.ru" in product.images


@pytest.mark.asyncio
async def test_process_product_missing_id(parser):
    result = await parser.process_product({"id": 0})
    assert result is None


@pytest.mark.asyncio
async def test_parse_catalog(parser, mock_api):
    mock_api.search_items.side_effect = [
        [{"id": 1}, {"id": 2}],
        [{"id": 3}],
        [],
    ]

    with patch.object(parser, "process_product", new_callable=AsyncMock) as mock_process:
        mock_process.side_effect = lambda x: Product(
            url="", sku=x["id"], name="P", price=1.0, description="",
            images="", characteristics="", seller_name="", seller_url="",
            sizes="", stock_leftover=0, rating=0.0, review_count=0, country_of_origin=""
        )
        products = await parser.parse_catalog("query", 3)

    assert len(products) == 3
    assert mock_api.search_items.call_count == 3
    assert mock_process.call_count == 3

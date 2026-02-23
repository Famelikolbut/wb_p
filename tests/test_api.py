import pytest
from unittest.mock import AsyncMock, MagicMock
from api.wildberries import WildberriesApi


@pytest.fixture
def mock_client():
    client = MagicMock()
    client.get = AsyncMock()
    return client


@pytest.fixture
def api(mock_client):
    return WildberriesApi(client=mock_client)


@pytest.mark.asyncio
async def test_search_items_success(api, mock_client):
    mock_client.get.return_value = {
        "data": {
            "products": [
                {"id": 1, "name": "Item 1"},
                {"id": 2, "name": "Item 2"},
            ]
        }
    }
    items = await api.search_items("test_query", 1)
    assert len(items) == 2
    assert items[0]["name"] == "Item 1"
    mock_client.get.assert_called_once()
    assert "query=test_query" in mock_client.get.call_args[0][0]


@pytest.mark.asyncio
async def test_search_items_new_format(api, mock_client):
    mock_client.get.return_value = {
        "products": [
            {"id": 3, "name": "Item 3"},
        ]
    }
    items = await api.search_items("test_query", 1)
    assert len(items) == 1
    assert items[0]["name"] == "Item 3"


@pytest.mark.asyncio
async def test_search_items_empty(api, mock_client):
    mock_client.get.return_value = None
    items = await api.search_items("test_query", 1)
    assert items == []


@pytest.mark.asyncio
async def test_get_item_info(api, mock_client):
    mock_client.get.return_value = {"description": "Test info"}
    info = await api.get_item_info(12345)
    assert info == {"description": "Test info"}
    called_url = mock_client.get.call_args[0][0]
    assert "card.json" in called_url
    assert "wbbasket.ru" in called_url


@pytest.mark.asyncio
async def test_get_item_info_empty(api, mock_client):
    mock_client.get.return_value = None
    info = await api.get_item_info(12345)
    assert info == {}


@pytest.mark.asyncio
async def test_get_seller_info_returns_fallback(api):
    info = await api.get_seller_info(123, fallback_name="Test Seller")
    assert info == {"supplierName": "Test Seller"}


def test_extract_price_new_format(api):
    item = {
        "sizes": [
            {"price": {"basic": 1000000, "product": 414400}},
        ]
    }
    assert api.extract_price(item) == 4144.0


def test_extract_price_fallback(api):
    item = {"salePriceU": 50000}
    assert api.extract_price(item) == 500.0


def test_extract_seller_name(api):
    assert api.extract_seller_name({"supplier": "BrandX"}) == "BrandX"
    assert api.extract_seller_name({"brand": "BrandY"}) == "BrandY"
    assert api.extract_seller_name({}) == "Неизвестно"


def test_get_basket_host(api):
    assert api._get_basket_host(0) == "basket-01.wbbasket.ru"
    assert api._get_basket_host(15000000) == "basket-02.wbbasket.ru"
    assert api._get_basket_host(177484293) == "basket-12.wbbasket.ru"
    assert api._get_basket_host(290000000) == "basket-18.wbbasket.ru"

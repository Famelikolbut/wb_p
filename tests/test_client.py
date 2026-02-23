import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from core.client import AioHttpClient


@pytest.fixture
def http_client():
    return AioHttpClient(retries=1)


@pytest.mark.asyncio
async def test_get_session_creates_once(http_client):
    session1 = await http_client._get_session()
    session2 = await http_client._get_session()
    assert session1 is session2
    await http_client.close()


@pytest.mark.asyncio
async def test_close_clears_session(http_client):
    await http_client._get_session()
    assert http_client._session is not None
    await http_client.close()
    assert http_client._session is None


@pytest.mark.asyncio
async def test_get_success(http_client):
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"test": "data"}

    with patch("core.client.AsyncSession.get", new_callable=AsyncMock, return_value=mock_response):
        result = await http_client.get("http://example.com")
    assert result == {"test": "data"}
    await http_client.close()


@pytest.mark.asyncio
async def test_get_404_returns_none(http_client):
    mock_response = MagicMock()
    mock_response.status_code = 404

    with patch("core.client.AsyncSession.get", new_callable=AsyncMock, return_value=mock_response):
        result = await http_client.get("http://example.com/notfound")
    assert result is None
    await http_client.close()


@pytest.mark.asyncio
async def test_get_exception_returns_none(http_client):
    with patch("core.client.AsyncSession.get", new_callable=AsyncMock, side_effect=Exception("Connection error")):
        result = await http_client.get("http://example.com/error")
    assert result is None
    await http_client.close()


@pytest.mark.asyncio
async def test_get_text_return(http_client):
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.text = "text_data"

    with patch("core.client.AsyncSession.get", new_callable=AsyncMock, return_value=mock_response):
        result = await http_client.get("http://example.com", return_json=False)
    assert result == "text_data"
    await http_client.close()


@pytest.mark.asyncio
async def test_get_with_params(http_client):
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {}

    with patch("core.client.AsyncSession.get", new_callable=AsyncMock, return_value=mock_response) as mock_get:
        await http_client.get("http://example.com", params={"key": "value"})
        called_url = mock_get.call_args[0][0]
        assert "key=value" in called_url
    await http_client.close()

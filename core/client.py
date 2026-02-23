import asyncio
import logging
import urllib.parse
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

from curl_cffi.requests import AsyncSession

logger = logging.getLogger(__name__)


class BaseHttpClient(ABC):
    @abstractmethod
    async def get(self, url: str, params: Optional[Dict[str, Any]] = None, return_json: bool = True) -> Any:
        pass

    @abstractmethod
    async def close(self):
        pass


class AioHttpClient(BaseHttpClient):
    _BASE_HEADERS = {
        "Accept": "*/*",
        "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Origin": "https://www.wildberries.ru",
        "Referer": "https://www.wildberries.ru/",
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "cross-site",
        "sec-ch-ua": '"Not A(Brand";v="99", "Google Chrome";v="110", "Chromium";v="110"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Windows"',
    }

    def __init__(self, retries: int = 3):
        self.retries = retries
        self._session: Optional[AsyncSession] = None

    async def _get_session(self) -> AsyncSession:
        if self._session is None:
            self._session = AsyncSession(
                impersonate="chrome110",
                headers=self._BASE_HEADERS,
                timeout=20,
            )
        return self._session

    async def get(self, url: str, params: Optional[Dict[str, Any]] = None, return_json: bool = True) -> Any:
        if params:
            query_string = urllib.parse.urlencode(params)
            url = f"{url}?{query_string}"

        session = await self._get_session()

        for attempt in range(self.retries):
            try:
                response = await session.get(url)

                if response.status_code == 200:
                    if return_json:
                        try:
                            return response.json()
                        except Exception:
                            logger.warning(f"Failed to parse JSON from {url}: {response.text[:300]}")
                            return None
                    else:
                        return response.text

                elif response.status_code == 429:
                    wait = 5 * (attempt + 1)
                    logger.warning(f"Rate limit (429) on {url}. Waiting {wait}s...")
                    await asyncio.sleep(wait)

                elif response.status_code == 404:
                    logger.debug(f"404 for {url}")
                    return None

                else:
                    logger.warning(f"HTTP {response.status_code} for {url}")

            except Exception as e:
                logger.warning(f"Attempt {attempt + 1} failed for {url}: {e}")

            if attempt < self.retries - 1:
                await asyncio.sleep(2 + attempt)

        return None

    async def close(self):
        if self._session:
            await self._session.close()
            self._session = None

import asyncio
import logging
import os
import sys

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.config import config
from core.client import AioHttpClient
from api.wildberries import WildberriesApi
from services.parser import ParserService
from services.exporter import ExcelExporter

logger = logging.getLogger(__name__)


async def main():
    logger.info("Starting Wildberries parser")

    http_client = AioHttpClient(retries=3)
    api_provider = WildberriesApi(client=http_client)
    parser_service = ParserService(api=api_provider)

    try:
        query = config.QUERY
        max_pages = config.MAX_PAGES
        logger.info(f"Parsing '{query}' for {max_pages} pages...")

        products = await parser_service.parse_catalog(query, max_pages)
        if not products:
            logger.warning("No products found")
            return

        logger.info(f"Extracted {len(products)} products. Exporting...")

        exporter = ExcelExporter(config.OUTPUT_FULL)
        exporter.export(products)
        exporter.filter_and_export(products, config.OUTPUT_FILTERED)

        logger.info("Parsing completed successfully.")

    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
    finally:
        await http_client.close()
        logger.info("HTTP client closed.")


if __name__ == "__main__":
    asyncio.run(main())

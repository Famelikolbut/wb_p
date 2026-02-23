import os
import logging
from dataclasses import dataclass


@dataclass
class Config:
    QUERY: str = "пальто из натуральной шерсти"
    MAX_PAGES: int = 3
    DELAY_BETWEEN_REQUESTS: float = 0.5
    OUTPUT_FULL: str = "catalog_full.xlsx"
    OUTPUT_FILTERED: str = "catalog_filtered.xlsx"
    LOG_LEVEL: int = logging.INFO


config = Config()

logging.basicConfig(
    level=config.LOG_LEVEL,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

import pytest
from core.config import Config

def test_config_defaults():
    config = Config()
    assert config.QUERY == "пальто из натуральной шерсти"
    assert config.MAX_PAGES == 3
    assert config.DELAY_BETWEEN_REQUESTS == 0.5
    assert config.OUTPUT_FULL == "catalog_full.xlsx"
    assert config.OUTPUT_FILTERED == "catalog_filtered.xlsx"

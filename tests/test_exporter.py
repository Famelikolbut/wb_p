import pytest
import pandas as pd
from services.exporter import ExcelExporter
from models.product import Product


@pytest.fixture
def products():
    return [
        Product(
            url="http://1", sku=1, name="P1", price=5000.0,
            description="D1", images="I1", characteristics="C1",
            seller_name="S1", seller_url="U1", sizes="M", stock_leftover=10,
            rating=4.8, review_count=100, country_of_origin="Россия"
        ),
        Product(
            url="http://2", sku=2, name="P2", price=15000.0,
            description="D2", images="I2", characteristics="C2",
            seller_name="S2", seller_url="U2", sizes="L", stock_leftover=5,
            rating=4.6, review_count=50, country_of_origin="Россия"
        ),
        Product(
            url="http://3", sku=3, name="P3", price=8000.0,
            description="D3", images="I3", characteristics="C3",
            seller_name="S3", seller_url="U3", sizes="S", stock_leftover=2,
            rating=4.2, review_count=20, country_of_origin="Китай"
        ),
    ]


def test_export_excel(products, tmp_path):
    output_file = tmp_path / "test_full.xlsx"
    exporter = ExcelExporter(str(output_file))
    exporter.export(products)

    assert output_file.exists()
    df = pd.read_excel(str(output_file))
    assert len(df) == 3
    assert df.iloc[0]["Артикул"] == 1
    assert df.iloc[0]["Рейтинг"] == 4.8


def test_export_empty(tmp_path):
    output_file = tmp_path / "empty.xlsx"
    exporter = ExcelExporter(str(output_file))
    exporter.export([])
    assert not output_file.exists()


def test_filter_and_export_excel(products, tmp_path):
    filtered_file = tmp_path / "test_filtered.xlsx"
    exporter = ExcelExporter("dummy.xlsx")
    exporter.filter_and_export(products, str(filtered_file))

    assert filtered_file.exists()
    df = pd.read_excel(str(filtered_file))
    assert len(df) == 1
    assert df.iloc[0]["Артикул"] == 1
    assert df.iloc[0]["Название"] == "P1"


def test_filter_excludes_high_price(products, tmp_path):
    filtered_file = tmp_path / "filtered2.xlsx"
    exporter = ExcelExporter("dummy.xlsx")
    exporter.filter_and_export(products, str(filtered_file))
    df = pd.read_excel(str(filtered_file))
    assert all(df["Цена"] <= 10000)


def test_filter_excludes_low_rating(products, tmp_path):
    filtered_file = tmp_path / "filtered3.xlsx"
    exporter = ExcelExporter("dummy.xlsx")
    exporter.filter_and_export(products, str(filtered_file))
    df = pd.read_excel(str(filtered_file))
    assert all(df["Рейтинг"] >= 4.5)

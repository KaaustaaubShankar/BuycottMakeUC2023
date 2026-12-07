"""Offline smoke test for the backend: fakes the go-upc lookup and uses a tiny synthetic CSV."""
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
import app as backend  # noqa: E402


class FakeResponse:
    def __init__(self, brand):
        self._brand = brand

    def json(self):
        return {"product": {"brand": self._brand}}


@pytest.fixture
def client(tmp_path, monkeypatch):
    rows = [
        {
            "company_name": "Coca-Cola",
            "sentiment": "Neutral",
            "title": f"Synthetic headline {i}",
            "url": f"https://example.com/{i}",
            "positive_confidence_percent": 10.0 + i,
            "negative_confidence_percent": 5.0,
        }
        for i in range(12)
    ]
    csv_path = tmp_path / "tagged.csv"
    pd.DataFrame(rows).to_csv(csv_path, index=False)
    monkeypatch.setenv("BUYCOTT_CSV", str(csv_path))
    monkeypatch.setenv("GO_UPC_API_KEY", "test-key")
    return backend.app.test_client()


def test_brand_maps_to_parent_and_returns_articles(client, monkeypatch):
    monkeypatch.setattr(backend.requests, "get", lambda url, params=None: FakeResponse("Sprite"))
    data = client.get("/companyname?barcode=000000000000").get_json()
    assert data["Company Name"] == "Sprite (Coca-Cola)"
    assert data["Sentiment"] == "Neutral"
    assert data["URL_1"] == "https://example.com/0"
    assert "Title_10" in data


def test_unknown_company_returns_neutral_placeholder(client, monkeypatch):
    monkeypatch.setattr(backend.requests, "get", lambda url, params=None: FakeResponse("Zzyzx Widgets"))
    data = client.get("/companyname?barcode=000000000000").get_json()
    assert data["Company Name"] == "Unknown_company"

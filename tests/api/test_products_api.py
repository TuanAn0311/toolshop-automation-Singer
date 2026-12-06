"""Sprint 2 API product contract and data driven search tests."""
import json
from pathlib import Path

import pytest

KEYWORDS = json.loads((Path(__file__).parents[2] / "data" / "search_keywords.json").read_text(encoding="utf-8-sig"))
pytestmark = [pytest.mark.api, pytest.mark.regression]


def test_products_response_has_pagination_and_valid_product_shape(api):
    """Goal: verify the products response contract.
    Precondition: the API is available.
    Expected: pagination fields and valid product objects are returned."""
    response = api.get("/products")
    assert response.status == 200, response.text()
    body = response.json()
    assert {"current_page", "data", "per_page", "total", "last_page"} <= body.keys()
    assert all(type(body[field]) is int for field in ("current_page", "per_page", "total", "last_page"))
    products = body["data"]
    assert isinstance(products, list) and 0 < len(products) <= body["per_page"]
    for product in products:
        assert isinstance(product["id"], (str, int))
        assert isinstance(product["name"], str) and product["name"].strip()
        assert float(product["price"]) > 0


@pytest.mark.parametrize("case", KEYWORDS, ids=[case["keyword"] for case in KEYWORDS])
def test_product_search_returns_only_matching_names(api, case):
    """Goal: search products by data driven keywords.
    Precondition: keyword cases are stored in the JSON data file.
    Expected: matching results contain the requested keyword in every name."""
    response = api.get("/products/search", params={"q": case["keyword"]})
    assert response.status == 200, response.text()
    body = response.json()
    products = body if isinstance(body, list) else body.get("data", [])
    assert products, f"No products found for {case['keyword']}"
    keyword = case["keyword"].casefold()
    unrelated_names = [product["name"] for product in products if keyword not in product["name"].casefold()]
    assert not unrelated_names, f"Unexpected results for {keyword!r}: {unrelated_names}"


@pytest.mark.smoke
def test_status_returns_toolshop(api):
    """Goal: check API health.
    Precondition: API endpoint is configured.
    Expected: status endpoint names the Toolshop application."""
    response = api.get("/status")
    assert response.status == 200, response.text()
    assert response.json()["app_name"] == "Toolshop"


@pytest.mark.parametrize(
    ("path", "expected_status"),
    [("/users/me", 401), ("/products/does-not-exist", 404)],
)
def test_protected_or_missing_resource_returns_expected_4xx(api, path, expected_status):
    """Goal: verify unauthenticated and missing resource errors.
    Precondition: no authorization token is sent.
    Expected: protected and missing resources return their documented 4xx status."""
    response = api.get(path)
    assert response.status == expected_status, response.text()

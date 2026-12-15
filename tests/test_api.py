"""
Integration tests for FastAPI REST endpoints using TestClient.
"""


def test_serve_dashboard(client):
    """GET / serves the single-page dashboard HTML."""
    res = client.get("/")
    assert res.status_code == 200
    assert "Retail" in res.text
    assert "TRACK_ID: PS03" in res.text


def test_api_health(client):
    """GET /api/health returns healthy status."""
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert data["track_id"] == "PS03"
    assert "database" in data


def test_api_kpis(client):
    """GET /api/kpis returns executive revenue and profit KPIs."""
    res = client.get("/api/kpis")
    assert res.status_code == 200
    data = res.json()
    assert data["total_revenue"] > 100000.0
    assert data["total_profit"] > 50000.0
    assert data["total_orders"] == 1495
    assert data["critical_risk_count"] == 4


def test_api_sales_trends(client):
    """GET /api/sales/trends returns 30-day time-series array."""
    res = client.get("/api/sales/trends")
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 30
    assert "daily_revenue" in data[0]
    assert "daily_profit" in data[0]


def test_api_categories(client):
    """GET /api/categories returns breakdown across all 5 categories."""
    res = client.get("/api/categories")
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 5
    assert "category" in data[0]
    assert "total_revenue" in data[0]


def test_api_channels(client):
    """GET /api/channels returns In-Store vs Online split."""
    res = client.get("/api/channels")
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 2
    channels = {c["channel"] for c in data}
    assert channels == {"In-Store", "Online"}


def test_api_top_products(client):
    """GET /api/top-products returns top 5 ranked products."""
    res = client.get("/api/top-products")
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 5
    assert data[0]["rank"] == 1
    assert data[0]["name"] == "Ultra ANC Wireless Headphones"


def test_api_inventory(client):
    """GET /api/inventory returns catalog of 25 products with DOI runway."""
    res = client.get("/api/inventory")
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 25
    assert "days_of_inventory" in data[0]
    assert "risk_status" in data[0]


def test_api_risks(client):
    """GET /api/risks returns 4 critical low-stock items."""
    res = client.get("/api/risks")
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 4
    for item in data:
        assert item["risk_status"] == "CRITICAL"


def test_api_suppliers(client):
    """GET /api/suppliers returns supplier performance and exposure."""
    res = client.get("/api/suppliers")
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 5
    assert "supplier_name" in data[0]
    assert "risk_exposure" in data[0]


def test_api_inventory_summary(client):
    """GET /api/inventory/summary returns executive stock health."""
    res = client.get("/api/inventory/summary")
    assert res.status_code == 200
    data = res.json()
    assert data["total_skus"] == 25
    assert data["critical_skus_count"] == 4


def test_api_export_purchase_orders(client):
    """GET /api/export/purchase-orders returns downloadable CSV."""
    res = client.get("/api/export/purchase-orders")
    assert res.status_code == 200
    assert "text/csv" in res.headers["content-type"]
    assert "PO_Number" in res.text


def test_api_copilot_chat(client):
    """POST /api/copilot/chat returns grounded response."""
    res = client.post("/api/copilot/chat", json={"query": "Which products need attention today?"})
    assert res.status_code == 200
    data = res.json()
    assert "answer" in data
    assert "evidence_metrics" in data
    assert len(data["evidence_metrics"]) == 4
    assert data["intent"] == "CRITICAL_INVENTORY_ATTENTION"


def test_api_inventory_abc(client):
    """GET /api/inventory/abc returns Pareto ABC inventory classification."""
    res = client.get("/api/inventory/abc")
    assert res.status_code == 200
    data = res.json()
    assert data["total_skus"] == 25
    assert "summary" in data
    assert "class_a" in data["summary"]
    assert "class_b" in data["summary"]
    assert "class_c" in data["summary"]


def test_api_inventory_eoq(client):
    """GET /api/inventory/eoq returns Economic Order Quantity for all SKUs."""
    res = client.get("/api/inventory/eoq")
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 25
    assert "eoq_units" in data[0]
    assert "optimal_orders_per_year" in data[0]


def test_api_inventory_turnover(client):
    """GET /api/inventory/turnover returns turnover ratio and DSI."""
    res = client.get("/api/inventory/turnover")
    assert res.status_code == 200
    data = res.json()
    assert "annualized_inventory_turnover_ratio" in data
    assert "days_sales_of_inventory_dsi" in data
    assert "slow_moving_skus_count" in data


def test_api_inventory_gmroi(client):
    """GET /api/inventory/gmroi returns GMROI matrix and quadrants."""
    res = client.get("/api/inventory/gmroi")
    assert res.status_code == 200
    data = res.json()
    assert data["total_skus"] == 25
    assert "store_average_gmroi" in data
    assert "quadrants" in data
    assert len(data["quadrants"]["stars"]) > 0


def test_api_inventory_forecast(client):
    """GET /api/inventory/forecast returns forward demand and safety stock."""
    res = client.get("/api/inventory/forecast?days=7")
    assert res.status_code == 200
    data = res.json()
    assert data["forecast_horizon_days"] == 7
    assert data["total_projected_revenue"] > 10000.0
    assert len(data["products"]) == 25


def test_api_product_details_found_and_not_found(client):
    """GET /api/products/{identifier} returns product details by SKU/ID or 404."""
    # Lookup by SKU
    res = client.get("/api/products/SKU-ELC-001")
    assert res.status_code == 200
    data = res.json()
    assert data["name"] == "Ultra ANC Wireless Headphones"
    assert data["sku"] == "SKU-ELC-001"
    assert data["found"] is True

    # Lookup by numeric ID
    res_id = client.get("/api/products/15")
    assert res_id.status_code == 200
    assert res_id.json()["sku"] == "SKU-HOM-005"

    # Lookup non-existent product returns 404
    res_404 = client.get("/api/products/NonExistentProductXYZ")
    assert res_404.status_code == 404


def test_api_inventory_reorder_plan(client):
    """GET /api/inventory/reorder-plan simulates prioritized restock allocation."""
    res = client.get("/api/inventory/reorder-plan?budget=5000")
    assert res.status_code == 200
    data = res.json()
    assert data["budget_limit"] == 5000.0
    assert data["capital_allocated"] <= 5000.0
    assert data["skus_funded_count"] > 0
    assert len(data["allocated_orders"]) == data["skus_funded_count"]

    # Negative budget returns HTTP 400
    res_err = client.get("/api/inventory/reorder-plan?budget=-100")
    assert res_err.status_code == 400


def test_api_sales_weekdays(client):
    """GET /api/sales/weekdays returns 7-day breakdown and weekend lift."""
    res = client.get("/api/sales/weekdays")
    assert res.status_code == 200
    data = res.json()
    assert data["peak_day"] == "Saturday"
    assert len(data["daily_breakdown"]) == 7


def test_api_export_inventory_report(client):
    """GET /api/export/inventory-report returns downloadable full catalog CSV."""
    res = client.get("/api/export/inventory-report")
    assert res.status_code == 200
    assert "text/csv" in res.headers["content-type"]
    assert "ABC_Class" in res.text
    assert len(res.text.strip().splitlines()) == 26

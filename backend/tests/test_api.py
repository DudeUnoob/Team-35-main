"""
Basic API tests for Policy Monitoring endpoints
Run with: pytest tests/
"""
import pytest
from datetime import date
from fastapi.testclient import TestClient
from app.main import app
from app.models import ZipPoverty, DemographicSegment, DemographicCategory
from app.services import database

client = TestClient(app)


def test_root_endpoint():
    """Test root endpoint returns basic info"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "online"
    assert "BHA Policy Monitoring" in data["app"]


def test_health_check():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_get_alerts_endpoint():
    """Test alerts endpoint is accessible"""
    response = client.get("/api/policy/alerts")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_sources_endpoint():
    """Test sources endpoint is accessible"""
    response = client.get("/api/policy/sources")
    assert response.status_code == 200
    # May be empty initially, but should return a list
    assert isinstance(response.json(), list)


def test_get_stats_endpoint():
    """Test stats endpoint"""
    response = client.get("/api/policy/stats")
    assert response.status_code == 200
    data = response.json()
    assert "total_alerts" in data
    assert "by_category" in data


def test_policy_query_endpoint():
    """Test policy research query endpoint"""
    query = {
        "query": "What are mobile health unit requirements in Texas?",
        "location": "Texas"
    }
    response = client.post("/api/policy/query", json=query)
    assert response.status_code == 200
    data = response.json()
    assert "summary" in data
    assert "requirements" in data


@pytest.mark.asyncio
async def test_alert_filtering():
    """Test alert filtering by type"""
    # Test each alert type filter
    for alert_type in ["URGENT", "MONITOR", "FYI"]:
        response = client.get(f"/api/policy/alerts?type={alert_type}")
        assert response.status_code == 200


def test_poverty_heatmap_endpoint(monkeypatch):
    """Ensure poverty heatmap endpoint returns data structure"""

    async def mock_get_poverty_heatmap(state=None, limit=200):
        return [
            ZipPoverty(
                id="1",
                zip_code="75001",
                state="TX",
                county="Dallas County",
                poverty_rate=0.28,
                below_poverty=2800,
                population=10000,
                latitude=32.9618,
                longitude=-96.8292,
                data_source="ACS 2022",
                last_refreshed=date(2024, 1, 1)
            )
        ]

    monkeypatch.setattr(
        database.db_service,
        "get_poverty_heatmap",
        mock_get_poverty_heatmap
    )

    response = client.get("/api/policy/heatmap/poverty")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert data[0]["zip_code"] == "75001"
    assert "poverty_rate" in data[0]


def test_demographics_endpoint(monkeypatch):
    """Ensure demographics endpoint returns structured segments"""

    async def mock_get_demographic_segments(category=None, limit=100):
        return [
            DemographicSegment(
                id="1",
                category=DemographicCategory.AGE_RANGE,
                label="40-49",
                count=420,
                percentage=28.5,
                metadata={"median_age": 44},
            )
        ]

    monkeypatch.setattr(
        database.db_service,
        "get_demographic_segments",
        mock_get_demographic_segments
    )

    response = client.get("/api/policy/demographics?category=age_range")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert data[0]["label"] == "40-49"
    assert data[0]["category"] == "age_range"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

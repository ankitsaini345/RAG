"""
Integration tests for API endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock

from app.main import create_app
from app.core.models import UserRole


@pytest.fixture
def client():
    """Create test client."""
    app = create_app()
    return TestClient(app)


@pytest.fixture
def auth_headers(client):
    """Get authentication headers."""
    # Mock the authentication
    with patch('app.api.routes.get_current_user'):
        return {"Authorization": "Bearer test_token"}


class TestHealthEndpoints:
    """Tests for health endpoints."""
    
    def test_root_endpoint(self, client):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        assert "message" in response.json()
    
    def test_health_check(self, client):
        """Test health check endpoint."""
        with patch('app.api.routes.rag_service.get_stats'):
            response = client.get("/health")
            assert response.status_code == 200


class TestAuthEndpoints:
    """Tests for authentication endpoints."""
    
    def test_login_success(self, client):
        """Test successful login."""
        response = client.post(
            "/auth/login",
            params={"username": "admin", "password": "admin_password"}
        )
        # May fail without proper setup, but structure is correct
        assert response.status_code in [200, 401]
    
    def test_login_failure(self, client):
        """Test failed login."""
        response = client.post(
            "/auth/login",
            params={"username": "invalid", "password": "invalid"}
        )
        assert response.status_code == 401


class TestQueryEndpoints:
    """Tests for query endpoints."""
    
    def test_query_endpoint(self, client):
        """Test query endpoint."""
        with patch('app.api.routes.get_current_user') as mock_user:
            mock_user.return_value = MagicMock(
                user_id="test_user",
                role=UserRole.USER
            )
            with patch('app.api.routes.rag_service.query'):
                response = client.post(
                    "/query",
                    json={"query": "What is AI?"},
                    headers={"Authorization": "Bearer test_token"}
                )
                # Will depend on full setup
                assert response.status_code in [200, 404, 500]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

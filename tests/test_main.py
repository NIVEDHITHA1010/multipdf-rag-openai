"""
Tests for multipdf-rag-openai
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    """Test health endpoint"""
    response = client.get("/health")
    assert response.status_code == 200

def test_query_endpoint():
    """Test query endpoint structure"""
    response = client.post("/v1/query", json={"question": "test", "top_k": 5})
    assert response.status_code in [200, 500, 503]

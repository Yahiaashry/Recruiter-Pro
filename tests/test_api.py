"""
PHASE 3, STEP 14: API Endpoint Tests
Test suite for FastAPI endpoints
"""
import pytest
from fastapi.testclient import TestClient
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from api import app

# Create test client
client = TestClient(app)


class TestHealthEndpoint:
    """Test health check endpoint."""
    
    def test_health_check_returns_200(self):
        """Health endpoint should return 200 OK."""
        response = client.get("/health")
        assert response.status_code == 200
    
    def test_health_check_structure(self):
        """Health endpoint should return expected structure."""
        response = client.get("/health")
        data = response.json()
        
        assert "status" in data
        assert "agents_loaded" in data
        assert "llm_enabled" in data
        assert "jobs_loaded" in data
        
        # Check agents_loaded structure
        agents = data["agents_loaded"]
        assert "agent1_parser" in agents
        assert "agent2_extractor" in agents
        assert "agent3_matcher" in agents
        assert "agent4_explainer" in agents
        assert "agent5_analytics" in agents


class TestRootEndpoint:
    """Test root endpoint."""
    
    def test_root_returns_200(self):
        """Root endpoint should return 200 OK."""
        response = client.get("/")
        assert response.status_code == 200
    
    def test_root_contains_api_info(self):
        """Root should contain API information."""
        response = client.get("/")
        data = response.json()
        
        assert "message" in data
        assert "version" in data
        assert "docs" in data


class TestJobsEndpoint:
    """Test jobs listing endpoint."""
    
    def test_jobs_list_returns_200(self):
        """Jobs endpoint should return 200 OK."""
        response = client.get("/jobs")
        assert response.status_code == 200
    
    def test_jobs_list_returns_array(self):
        """Jobs endpoint should return an array."""
        response = client.get("/jobs")
        data = response.json()
        assert isinstance(data, list)
    
    def test_jobs_list_with_limit(self):
        """Jobs endpoint should respect limit parameter."""
        response = client.get("/jobs?limit=5")
        assert response.status_code == 200
        data = response.json()
        assert len(data) <= 5
    
    def test_job_structure(self):
        """Each job should have expected fields."""
        response = client.get("/jobs?limit=1")
        data = response.json()
        
        if len(data) > 0:
            job = data[0]
            assert "job_id" in job
            assert "job_title" in job
            assert "role_category" in job
            assert "skills_required" in job


class TestParseProfileEndpoint:
    """Test profile parsing endpoint."""
    
    def test_parse_profile_with_valid_input(self):
        """Parse profile should work with valid input."""
        payload = {
            "profile_text": "Software Engineer with 5 years of Python experience. Expert in FastAPI, Django, and PostgreSQL."
        }
        response = client.post("/parse-profile", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert "profile_id" in data
        assert "status" in data
        assert "parsed_profile" in data
    
    def test_parse_profile_with_empty_text_fails(self):
        """Parse profile should fail with empty text."""
        payload = {
            "profile_text": ""
        }
        response = client.post("/parse-profile", json=payload)
        assert response.status_code == 422  # Validation error
    
    def test_parse_profile_with_too_long_text_fails(self):
        """Parse profile should fail with text exceeding max length."""
        payload = {
            "profile_text": "a" * 51000  # Exceeds 50,000 char limit
        }
        response = client.post("/parse-profile", json=payload)
        assert response.status_code == 422  # Validation error
    
    def test_parse_profile_with_whitespace_only_fails(self):
        """Parse profile should fail with whitespace-only text."""
        payload = {
            "profile_text": "   \n\n   \t\t  "
        }
        response = client.post("/parse-profile", json=payload)
        assert response.status_code == 422  # Validation error


class TestMatchEndpoint:
    """Test profile matching endpoint."""
    
    def test_match_with_valid_input(self):
        """Match endpoint should work with valid input."""
        payload = {
            "profile_text": "Software Engineer with 5 years experience in Python, FastAPI, Docker, PostgreSQL. Built multiple REST APIs.",
            "top_k": 5,
            "make_decisions": True
        }
        response = client.post("/match", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert "profile_id" in data
        assert "candidate_name" in data
        assert "total_jobs_scored" in data
        assert "top_matches" in data
        assert "processing_time_seconds" in data
    
    def test_match_response_structure(self):
        """Match response should have expected structure."""
        payload = {
            "profile_text": "Python developer with React and PostgreSQL skills.",
            "top_k": 3
        }
        response = client.post("/match", json=payload)
        data = response.json()
        
        assert isinstance(data["top_matches"], list)
        assert len(data["top_matches"]) <= 3
        
        if len(data["top_matches"]) > 0:
            match = data["top_matches"][0]
            assert "job_id" in match
            assert "job_title" in match
            assert "match_label" in match
            assert "confidence" in match
            assert "skill_match" in match
            assert "experience_match_score" in match
    
    def test_match_with_empty_profile_fails(self):
        """Match should fail with empty profile text."""
        payload = {
            "profile_text": "",
            "top_k": 5
        }
        response = client.post("/match", json=payload)
        assert response.status_code == 422  # Validation error
    
    def test_match_with_invalid_top_k_fails(self):
        """Match should fail with invalid top_k value."""
        payload = {
            "profile_text": "Python developer",
            "top_k": 100  # Exceeds max of 50
        }
        response = client.post("/match", json=payload)
        assert response.status_code == 422  # Validation error
    
    def test_match_with_zero_top_k_fails(self):
        """Match should fail with top_k of 0."""
        payload = {
            "profile_text": "Python developer",
            "top_k": 0
        }
        response = client.post("/match", json=payload)
        assert response.status_code == 422  # Validation error
    
    def test_match_without_decisions(self):
        """Match should work without decision making."""
        payload = {
            "profile_text": "Java developer with Spring Boot experience",
            "top_k": 5,
            "make_decisions": False
        }
        response = client.post("/match", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        # When make_decisions is False, decision should be None
        if len(data["top_matches"]) > 0:
            match = data["top_matches"][0]
            assert match["decision"] is None


class TestInputValidation:
    """Test input validation across endpoints."""
    
    def test_profile_text_max_length_enforced(self):
        """Profile text should not exceed 50,000 characters."""
        long_text = "a" * 50001
        payload = {
            "profile_text": long_text
        }
        response = client.post("/parse-profile", json=payload)
        assert response.status_code == 422
    
    def test_profile_id_max_length_enforced(self):
        """Profile ID should not exceed 100 characters."""
        payload = {
            "profile_text": "Test profile",
            "profile_id": "a" * 101
        }
        response = client.post("/parse-profile", json=payload)
        assert response.status_code == 422
    
    def test_top_k_range_validation(self):
        """top_k should be between 1 and 50."""
        # Test below range
        payload = {
            "profile_text": "Test",
            "top_k": 0
        }
        response = client.post("/match", json=payload)
        assert response.status_code == 422
        
        # Test above range
        payload["top_k"] = 51
        response = client.post("/match", json=payload)
        assert response.status_code == 422


class TestErrorHandling:
    """Test error handling."""
    
    def test_malformed_json_returns_422(self):
        """Malformed JSON should return 422."""
        response = client.post(
            "/match",
            data="not json",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422
    
    def test_missing_required_field_returns_422(self):
        """Missing required fields should return 422."""
        payload = {
            "top_k": 5
            # Missing profile_text
        }
        response = client.post("/match", json=payload)
        assert response.status_code == 422


# Run tests with: pytest tests/test_api.py -v
if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])

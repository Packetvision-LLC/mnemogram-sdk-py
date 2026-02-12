"""Tests for MnemogramClient"""

import pytest
from unittest.mock import Mock, patch, mock_open
from datetime import datetime
import httpx

from mnemogram.client import MnemogramClient
from mnemogram.exceptions import ValidationError, AuthenticationError, APIError
from mnemogram.types import Memory, SearchResult, Usage, APIKey


class TestMnemogramClient:
    
    def test_init_requires_api_key(self):
        with pytest.raises(ValidationError):
            MnemogramClient("")
    
    def test_init_with_custom_base_url(self):
        client = MnemogramClient("test-key", "https://custom.api.com/")
        assert client.base_url == "https://custom.api.com"
        client.close()
    
    def test_context_manager(self):
        with MnemogramClient("test-key") as client:
            assert client.api_key == "test-key"
    
    @patch('httpx.Client')
    def test_make_request_success(self, mock_httpx):
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"success": True}
        mock_httpx.return_value.request.return_value = mock_response
        
        client = MnemogramClient("test-key")
        result = client._make_request("GET", "/test")
        
        assert result == {"success": True}
        client.close()
    
    @patch('httpx.Client')
    def test_make_request_auth_error(self, mock_httpx):
        mock_response = Mock()
        mock_response.status_code = 401
        mock_httpx.return_value.request.return_value = mock_response
        
        client = MnemogramClient("test-key")
        
        with pytest.raises(AuthenticationError):
            client._make_request("GET", "/test")
        
        client.close()
    
    @patch('httpx.Client')
    def test_make_request_api_error(self, mock_httpx):
        mock_response = Mock()
        mock_response.status_code = 500
        mock_response.json.return_value = {"error": "Server error"}
        mock_httpx.return_value.request.return_value = mock_response
        
        client = MnemogramClient("test-key")
        
        with pytest.raises(APIError) as exc_info:
            client._make_request("GET", "/test")
        
        assert exc_info.value.status_code == 500
        client.close()
    
    @patch('httpx.Client')
    @patch("builtins.open", new_callable=mock_open, read_data=b"test file content")
    @patch('pathlib.Path.exists', return_value=True)
    def test_ingest(self, mock_exists, mock_file, mock_httpx):
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "id": "mem-123",
            "name": "Test Memory",
            "description": "A test memory",
            "created_at": "2023-01-01T00:00:00Z",
            "updated_at": "2023-01-01T00:00:00Z",
            "size": 1024,
            "status": "ready"
        }
        mock_httpx.return_value.request.return_value = mock_response
        
        client = MnemogramClient("test-key")
        memory = client.ingest("Test Memory", "A test memory", "/path/to/file.txt")
        
        assert isinstance(memory, Memory)
        assert memory.id == "mem-123"
        assert memory.name == "Test Memory"
        client.close()
    
    @patch('httpx.Client')
    def test_search(self, mock_httpx):
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "results": [
                {
                    "id": "result-1",
                    "content": "Test content",
                    "score": 0.95,
                    "metadata": {"source": "test"}
                }
            ]
        }
        mock_httpx.return_value.request.return_value = mock_response
        
        client = MnemogramClient("test-key")
        results = client.search("mem-123", "test query")
        
        assert len(results) == 1
        assert isinstance(results[0], SearchResult)
        assert results[0].content == "Test content"
        assert results[0].memory_id == "mem-123"
        client.close()
    
    @patch('httpx.Client')
    def test_recall(self, mock_httpx):
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "results": [
                {
                    "id": "result-1",
                    "content": "Test content",
                    "score": 0.95,
                    "metadata": {"source": "test"},
                    "memory_id": "mem-123"
                }
            ]
        }
        mock_httpx.return_value.request.return_value = mock_response
        
        client = MnemogramClient("test-key")
        results = client.recall("test query")
        
        assert len(results) == 1
        assert isinstance(results[0], SearchResult)
        assert results[0].memory_id == "mem-123"
        client.close()
    
    @patch('httpx.Client')
    def test_list_memories(self, mock_httpx):
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "memories": [
                {
                    "id": "mem-123",
                    "name": "Test Memory",
                    "description": "A test memory",
                    "created_at": "2023-01-01T00:00:00Z",
                    "updated_at": "2023-01-01T00:00:00Z", 
                    "size": 1024,
                    "status": "ready"
                }
            ]
        }
        mock_httpx.return_value.request.return_value = mock_response
        
        client = MnemogramClient("test-key")
        memories = client.list_memories()
        
        assert len(memories) == 1
        assert isinstance(memories[0], Memory)
        assert memories[0].name == "Test Memory"
        client.close()
    
    @patch('httpx.Client')
    def test_delete_memory(self, mock_httpx):
        mock_response = Mock()
        mock_response.status_code = 204
        mock_response.json.return_value = {}
        mock_httpx.return_value.request.return_value = mock_response
        
        client = MnemogramClient("test-key")
        result = client.delete_memory("mem-123")
        
        assert result is True
        client.close()
    
    @patch('httpx.Client')
    def test_get_usage(self, mock_httpx):
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "total_requests": 100,
            "total_memories": 5,
            "total_storage_bytes": 1048576,
            "current_period_requests": 50,
            "current_period_start": "2023-01-01T00:00:00Z",
            "current_period_end": "2023-01-31T23:59:59Z"
        }
        mock_httpx.return_value.request.return_value = mock_response
        
        client = MnemogramClient("test-key")
        usage = client.get_usage()
        
        assert isinstance(usage, Usage)
        assert usage.total_requests == 100
        assert usage.total_memories == 5
        client.close()
    
    @patch('httpx.Client')
    def test_create_api_key(self, mock_httpx):
        mock_response = Mock()
        mock_response.status_code = 201
        mock_response.json.return_value = {
            "id": "key-123",
            "name": "Test Key",
            "key": "mnemo_test_key_value",
            "created_at": "2023-01-01T00:00:00Z"
        }
        mock_httpx.return_value.request.return_value = mock_response
        
        client = MnemogramClient("test-key")
        api_key = client.create_api_key("Test Key")
        
        assert isinstance(api_key, APIKey)
        assert api_key.name == "Test Key"
        assert api_key.key == "mnemo_test_key_value"
        client.close()
    
    @patch('httpx.Client')
    def test_revoke_api_key(self, mock_httpx):
        mock_response = Mock()
        mock_response.status_code = 204
        mock_response.json.return_value = {}
        mock_httpx.return_value.request.return_value = mock_response
        
        client = MnemogramClient("test-key")
        result = client.revoke_api_key("key-123")
        
        assert result is True
        client.close()
    
    def test_ingest_file_not_found(self):
        client = MnemogramClient("test-key")
        
        with pytest.raises(ValidationError):
            client.ingest("Test", "Description", "/nonexistent/file.txt")
        
        client.close()
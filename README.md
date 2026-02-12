# Mnemogram Python SDK

A Python client library for the Mnemogram API - your personal memory management service.

## Installation

```bash
pip install mnemogram
```

## Quick Start

```python
from mnemogram import MnemogramClient

# Initialize the client
client = MnemogramClient(api_key="your-api-key")

# Upload a memory
memory = client.ingest(
    name="My Research Notes",
    description="Notes from my research on AI",
    file_path="research.pdf"
)

# Search within a specific memory
results = client.search(memory.id, "What is neural attention?")
for result in results:
    print(f"Score: {result.score}")
    print(f"Content: {result.content}")

# Search across all memories
all_results = client.recall("machine learning concepts")

# List all memories
memories = client.list_memories()
for memory in memories:
    print(f"{memory.name}: {memory.description}")
```

## Usage

### Client Initialization

```python
from mnemogram import MnemogramClient

# Using default API endpoint
client = MnemogramClient(api_key="your-api-key")

# Using custom endpoint (for testing or enterprise)
client = MnemogramClient(
    api_key="your-api-key", 
    base_url="https://api.custom.mnemogram.com"
)

# Enable client-side caching
client = MnemogramClient(
    api_key="your-api-key",
    cache=True,
    cache_ttl=300,  # 5 minutes TTL
    cache_max_entries=100  # Max 100 cached responses
)

# Using as context manager (recommended)
with MnemogramClient(api_key="your-api-key") as client:
    # Your operations here
    pass
```

### Memory Management

#### Upload a Memory

```python
memory = client.ingest(
    name="Project Documentation",
    description="Complete docs for the new project",
    file_path="/path/to/docs.pdf"
)
print(f"Memory created with ID: {memory.id}")
```

#### List Memories

```python
memories = client.list_memories()
for memory in memories:
    print(f"ID: {memory.id}")
    print(f"Name: {memory.name}")
    print(f"Size: {memory.size} bytes")
    print(f"Status: {memory.status}")
    print(f"Created: {memory.created_at}")
```

#### Delete a Memory

```python
success = client.delete_memory("memory-id")
if success:
    print("Memory deleted successfully")
```

### Searching

#### Search Within a Memory

```python
# Search within a specific memory
results = client.search("memory-id", "What are the key findings?")

for result in results:
    print(f"Score: {result.score}")
    print(f"Content: {result.content}")
    print(f"Metadata: {result.metadata}")
```

#### Search Across All Memories (Recall)

```python
# Search across all your memories
results = client.recall("project timeline")

for result in results:
    print(f"Memory ID: {result.memory_id}")
    print(f"Score: {result.score}")
    print(f"Content: {result.content}")
```

### API Key Management

```python
# List API keys
keys = client.list_api_keys()
for key in keys:
    print(f"Key: {key.name} (ID: {key.id})")

# Create new API key
new_key = client.create_api_key("My New Key")
print(f"New key created: {new_key.key}")

# Revoke an API key
client.revoke_api_key("key-id")
```

### Usage Statistics

```python
usage = client.get_usage()
print(f"Total requests: {usage.total_requests}")
print(f"Total memories: {usage.total_memories}")
print(f"Storage used: {usage.total_storage_bytes} bytes")
print(f"Current period requests: {usage.current_period_requests}")
```

## Caching

The SDK supports client-side caching for search and recall operations to improve performance and reduce API calls.

```python
# Initialize client with caching enabled
client = MnemogramClient(
    api_key="your-api-key",
    cache=True,
    cache_ttl=300,  # 5 minutes TTL (default)
    cache_max_entries=100  # Max 100 cached responses (default)
)

# First call hits the API
results1 = client.recall("machine learning")

# Second identical call returns cached result
results2 = client.recall("machine learning")  # From cache

# Check cache statistics
stats = client.get_cache_stats()
print(f"Cache size: {stats['size']}")
print(f"Cache enabled: {stats['enabled']}")

# Clear cache when needed
client.clear_cache()
```

**Caching behavior:**
- Only `search()` and `recall()` operations are cached
- Cache keys are based on query parameters and endpoint
- Cache automatically evicts expired entries
- LRU eviction when max entries exceeded
- Mutation operations (ingest, delete, etc.) are never cached
- Thread-safe implementation for concurrent usage

## Error Handling

The SDK provides specific exceptions for different error conditions:

```python
from mnemogram import (
    MnemogramClient,
    AuthenticationError,
    ValidationError,
    NotFoundError,
    RateLimitError,
    APIError
)

try:
    client = MnemogramClient(api_key="invalid-key")
    results = client.recall("test query")
except AuthenticationError:
    print("Invalid API key")
except ValidationError as e:
    print(f"Validation error: {e}")
except NotFoundError:
    print("Resource not found")
except RateLimitError:
    print("Rate limit exceeded")
except APIError as e:
    print(f"API error: {e} (status: {e.status_code})")
```

## Types

The SDK includes comprehensive type definitions:

```python
from mnemogram.types import (
    Memory,
    SearchResult,
    Usage,
    APIKey,
    IngestRequest,
    SearchRequest,
    RecallRequest
)
```

### Memory

```python
@dataclass
class Memory:
    id: str
    name: str
    description: str
    created_at: datetime
    updated_at: datetime
    size: int
    status: str
    metadata: Optional[Dict[str, Any]] = None
```

### SearchResult

```python
@dataclass
class SearchResult:
    id: str
    content: str
    score: float
    metadata: Dict[str, Any]
    memory_id: str
```

## Development

### Running Tests

```bash
# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run with coverage
pytest --cov=mnemogram
```

### Code Formatting

```bash
# Format code
black src/ tests/

# Sort imports
isort src/ tests/

# Lint
flake8 src/ tests/
```

## License

MIT License - see LICENSE file for details.

## Support

- GitHub Issues: [Report bugs or request features](https://github.com/stbain/mnemogram-sdk-py/issues)
- Documentation: [Full API documentation](https://docs.mnemogram.com)
- Email: support@mnemogram.com
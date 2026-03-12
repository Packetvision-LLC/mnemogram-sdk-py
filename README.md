# Mnemogram SDK for Python

A Python SDK for the Mnemogram API - your intelligent memory system for AI agents and applications.

## Installation

```bash
pip install mnemogram-sdk
```

## Quick Start

```python
from mnemogram import MnemogramClient

client = MnemogramClient(os.getenv("MNEMOGRAM_API_KEY"))
client.ingest("My Document", "Important project notes", "./document.pdf")
results = client.recall("project requirements")
```

## Table of Contents

- [Authentication](#authentication)
- [Configuration](#configuration)
- [API Reference](#api-reference)
  - [Memory Management](#memory-management)
  - [Search & Recall](#search--recall)
  - [API Key Management](#api-key-management)
  - [Usage Statistics](#usage-statistics)
- [Caching](#caching)
- [Error Handling](#error-handling)
- [Type Definitions](#type-definitions)
- [Examples](#examples)

## Authentication

Get your API key from the [Mnemogram dashboard](https://mnemogram.com/dashboard) and set it as an environment variable:

```bash
export MNEMOGRAM_API_KEY="your_api_key_here"
```

## Configuration

### Basic Configuration

```python
from mnemogram import MnemogramClient

client = MnemogramClient('your_api_key')
```

### Advanced Configuration

```python
from mnemogram import MnemogramClient

client = MnemogramClient(
    api_key='your_api_key',
    base_url='https://api.mnemogram.com',  # Custom API endpoint
    cache=True,                            # Enable caching
    cache_ttl=300,                         # Cache TTL in seconds
    cache_max_entries=100                  # Maximum cache entries
)
```

### Context Manager Usage

```python
from mnemogram import MnemogramClient

# Automatically handles connection cleanup
with MnemogramClient('your_api_key') as client:
    results = client.recall("search query")
    print(f"Found {len(results)} results")
```

## API Reference

### Memory Management

#### `ingest(name: str, description: str, file_path: str) -> Memory`

Upload a memory to Mnemogram.

```python
# Upload a document
memory = client.ingest(
    "Project Documentation", 
    "Complete project specifications", 
    "./project_docs.pdf"
)
print(f"Created memory: {memory.id}")
print(f"Status: {memory.status}")
```

#### `list_memories() -> List[Memory]`

List all memories in your account.

```python
memories = client.list_memories()
print(f"You have {len(memories)} memories")

for memory in memories:
    print(f"{memory.name}: {memory.description}")
    print(f"Status: {memory.status}, Size: {memory.size} bytes")
    print(f"Created: {memory.created_at}")
```

#### `delete_memory(memory_id: str) -> bool`

Delete a specific memory.

```python
success = client.delete_memory('memory_12345')
if success:
    print('Memory deleted successfully')
```

### Search & Recall

#### `search(memory_id: str, query: str) -> List[SearchResult]`

Search within a specific memory.

```python
results = client.search('memory_12345', 'API authentication methods')

for result in results:
    print(f"Score: {result.score}")
    print(f"Content: {result.content}")
    print(f"Metadata: {result.metadata}")
    print(f"Memory: {result.memory_id}")
```

#### `recall(query: str) -> List[SearchResult]`

Search across all memories.

```python
# Search all memories
results = client.recall('machine learning algorithms')

for result in results:
    print(f"Memory ID: {result.memory_id}")
    print(f"Content: {result.content}")
    print(f"Relevance: {result.score}")
```

### API Key Management

#### `list_api_keys() -> List[APIKey]`

List all API keys in your account.

```python
api_keys = client.list_api_keys()

for key in api_keys:
    print(f"{key.name}: {key.key[:8]}***")
    print(f"Created: {key.created_at}")
    print(f"Last used: {key.last_used or 'Never'}")
    print(f"Active: {key.is_active}")
```

#### `create_api_key(name: str) -> APIKey`

Create a new API key.

```python
new_key = client.create_api_key('Production Key')
print(f"New API key: {new_key.key}")
# Store this securely - it won't be shown again!
```

#### `revoke_api_key(key_id: str) -> bool`

Revoke an existing API key.

```python
success = client.revoke_api_key('key_12345')
if success:
    print('API key revoked')
```

### Usage Statistics

#### `get_usage() -> Usage`

Get your account usage statistics.

```python
usage = client.get_usage()

print(f"Total memories: {usage.total_memories}")
print(f"Storage used: {usage.total_storage_bytes} bytes")
print(f"Total requests: {usage.total_requests}")
print(f"Current period requests: {usage.current_period_requests}")
print(f"Period: {usage.current_period_start} to {usage.current_period_end}")
```

## Caching

Enable client-side caching to improve performance and reduce API calls:

```python
# Enable caching with default settings (5min TTL, 100 entries)
client = MnemogramClient('your_api_key', cache=True)

# Custom cache settings
client = MnemogramClient(
    'your_api_key',
    cache=True,
    cache_ttl=600,        # 10 minutes
    cache_max_entries=200 # 200 entries max
)
```

### Cache Management

```python
# Clear cache manually
client.clear_cache()

# Get cache statistics
stats = client.get_cache_stats()
print(f"Cache entries: {stats['size']}")
print(f"Cache enabled: {stats['enabled']}")
print(f"Max entries: {stats['max_entries']}")
print(f"Default TTL: {stats['default_ttl']}")
```

### What Gets Cached?

- Search and recall operations are automatically cached
- Memory listings and usage statistics are cached
- Ingest, delete, and API key operations are never cached
- Cache keys include the request method, endpoint, and parameters

## Error Handling

The SDK provides specific exception types for different error conditions:

```python
from mnemogram import (
    MnemogramClient,
    MnemogramError,
    AuthenticationError,
    APIError,
    ValidationError,
    NotFoundError,
    RateLimitError
)

try:
    client = MnemogramClient('invalid_key')
    results = client.recall('test query')
except AuthenticationError:
    print('Invalid API key')
except RateLimitError:
    print('Rate limit exceeded, please try again later')
except NotFoundError:
    print('Resource not found')
except ValidationError as e:
    print(f'Validation error: {e}')
except APIError as e:
    print(f'API error: {e}')
except MnemogramError as e:
    print(f'General error: {e}')
```

### Retry Logic with Exponential Backoff

```python
import time
import random

def robust_recall(client: MnemogramClient, query: str, max_retries: int = 3):
    """Recall with exponential backoff retry logic"""
    for attempt in range(max_retries):
        try:
            return client.recall(query)
        except RateLimitError:
            if attempt == max_retries - 1:
                raise
            # Exponential backoff with jitter
            wait_time = (2 ** attempt) + random.uniform(0, 1)
            time.sleep(wait_time)
        except (APIError, MnemogramError):
            if attempt == max_retries - 1:
                raise
            time.sleep(1)  # Brief pause before retry
    
    return []  # Fallback
```

## Type Definitions

The SDK provides comprehensive type hints for better development experience:

```python
from mnemogram import (
    MnemogramClient,
    Memory,
    SearchResult,
    Usage,
    APIKey,
    MnemogramError
)
from typing import List

def process_memories(memories: List[Memory]) -> None:
    """Process a list of memories with full type safety"""
    for memory in memories:
        # Type hints provide autocompletion and validation
        print(f"{memory.name}: {memory.status}")
        print(f"Created: {memory.created_at}")
        print(f"Size: {memory.size} bytes")

def analyze_results(results: List[SearchResult]) -> dict:
    """Analyze search results with type safety"""
    return {
        'total_results': len(results),
        'avg_score': sum(r.score for r in results) / len(results) if results else 0,
        'unique_memories': len(set(r.memory_id for r in results)),
        'top_result': results[0].content[:100] if results else None
    }
```

### Core Type Definitions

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

@dataclass 
class SearchResult:
    id: str
    content: str
    score: float
    metadata: Dict[str, Any]
    memory_id: str

@dataclass
class Usage:
    total_requests: int
    total_memories: int
    total_storage_bytes: int
    current_period_requests: int
    current_period_start: datetime
    current_period_end: datetime

@dataclass
class APIKey:
    id: str
    name: str
    key: str
    created_at: datetime
    last_used: Optional[datetime] = None
    is_active: bool = True
```

## Async Support (Coming Soon)

```python
# Future async support
from mnemogram import AsyncMnemogramClient

async def async_example():
    async with AsyncMnemogramClient('your_api_key') as client:
        results = await client.recall('async search query')
        return results
```

## Contributor Workflow

This repo owns its local quality gates via the included `Makefile`.

```bash
make install-dev
make lint
make typecheck
make test
make build
```

What each command does:
- `make lint` — runs `black --check`, `isort --check-only`, and `flake8` for `src/` and `tests/`
- `make typecheck` — runs `mypy` against the SDK package in `src/`
- `make test` — runs the pytest suite
- `make build` — builds source and wheel distributions with `python -m build`
- `make check` — runs lint, typecheck, test, and build in sequence

GitHub Actions runs the same commands on pushes and pull requests so local validation matches CI.

## Examples

See the [examples/](./examples/) directory for complete working examples:

- **[basic.py](./examples/basic.py)** - Simple ingest and search operations
- **[multi_agent.py](./examples/multi_agent.py)** - Multiple agents sharing memories
- **[caching.py](./examples/caching.py)** - Caching configuration and strategies
- **[batch_recall.py](./examples/batch_recall.py)** - Efficient batch processing

## Best Practices

### 1. Use Context Managers

```python
# Preferred: Automatic cleanup
with MnemogramClient(api_key) as client:
    results = client.recall("query")

# Alternative: Manual cleanup
client = MnemogramClient(api_key)
try:
    results = client.recall("query")
finally:
    client.close()
```

### 2. Enable Caching for Read-Heavy Workloads

```python
# Good for applications with repeated queries
client = MnemogramClient(api_key, cache=True, cache_ttl=600)
```

### 3. Handle Errors Gracefully

```python
try:
    results = client.recall("query")
except RateLimitError:
    # Implement backoff strategy
    pass
except AuthenticationError:
    # Handle authentication issues
    pass
```

### 4. Use Type Hints

```python
from typing import List
from mnemogram import SearchResult

def process_results(results: List[SearchResult]) -> dict:
    # Full type safety and IDE support
    pass
```

## Development

### Setting up Development Environment

```bash
git clone https://github.com/stbain/mnemogram-sdk-py.git
cd mnemogram-sdk-py
pip install -e ".[dev]"
```

### Running Tests

```bash
pytest tests/
```

### Type Checking

```bash
mypy src/mnemogram/
```

## License

MIT License - see [LICENSE](LICENSE) for details.

## Support

- Documentation: [https://docs.mnemogram.com](https://docs.mnemogram.com)
- Issues: [GitHub Issues](https://github.com/stbain/mnemogram-sdk-py/issues)
- Email: support@mnemogram.com

## Changelog

### v0.1.0
- Initial release
- Core client functionality
- Memory management operations
- Search and recall capabilities
- Caching support
- Comprehensive error handling
- Type hints and dataclass support
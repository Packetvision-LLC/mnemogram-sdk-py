#!/usr/bin/env python3
"""
Caching Configuration Examples

This example demonstrates different caching strategies and configurations
to optimize performance and reduce API calls.
"""

import os
import time
import tempfile
from mnemogram import MnemogramClient
from mnemogram.cache import TTLCache


def demonstrate_basic_caching():
    """Basic caching example"""
    print('\n🚀 Basic Caching Example')
    print('========================')
    
    # Enable caching with default settings (5min TTL, 100 entries)
    with MnemogramClient(os.getenv('MNEMOGRAM_API_KEY'), cache=True) as client:
        
        # Create some test queries
        queries = [
            'machine learning algorithms',
            'data preprocessing techniques',
            'neural network architecture',
            'model evaluation metrics'
        ]
        
        print('🔍 Making initial queries (will hit API)...')
        start_time = time.time()
        
        for query in queries:
            results = client.recall(query)
            print(f'   "{query}": {len(results)} results')
        
        first_run_time = time.time() - start_time
        print(f'⏱️  First run took: {first_run_time:.3f}s')
        
        # Get cache stats
        stats = client.get_cache_stats()
        print(f'📊 Cache stats: {stats["size"]} entries, enabled: {stats["enabled"]}')
        
        print('\n🔄 Repeating same queries (should use cache)...')
        cached_start_time = time.time()
        
        for query in queries:
            results = client.recall(query)
            print(f'   "{query}": {len(results)} results (cached)')
        
        cached_run_time = time.time() - cached_start_time
        print(f'⏱️  Cached run took: {cached_run_time:.3f}s')
        
        if cached_run_time > 0:
            improvement = first_run_time / cached_run_time
            print(f'🚀 Speed improvement: {improvement:.2f}x faster')


def demonstrate_advanced_caching():
    """Advanced caching configuration"""
    print('\n⚙️ Advanced Caching Configuration')
    print('=================================')
    
    # Short TTL cache for frequently changing data
    short_cache_client = MnemogramClient(
        os.getenv('MNEMOGRAM_API_KEY'),
        cache=True,
        cache_ttl=60,          # 1 minute TTL
        cache_max_entries=50   # Smaller cache
    )
    
    # Long TTL cache for stable data
    long_cache_client = MnemogramClient(
        os.getenv('MNEMOGRAM_API_KEY'),
        cache=True,
        cache_ttl=3600,        # 1 hour TTL
        cache_max_entries=500  # Larger cache
    )
    
    try:
        print('📊 Short TTL client - good for dynamic content:')
        short_stats = short_cache_client.get_cache_stats()
        print(f'   TTL: 60s, Max entries: 50, Current size: {short_stats["size"]}')
        
        print('📊 Long TTL client - good for stable reference data:')
        long_stats = long_cache_client.get_cache_stats()
        print(f'   TTL: 3600s, Max entries: 500, Current size: {long_stats["size"]}')
        
        # Demonstrate different use cases
        print('\n🔍 Using short cache for user-specific queries...')
        short_cache_client.recall('recent user feedback')
        
        print('📚 Using long cache for reference documentation...')
        long_cache_client.recall('API documentation specifications')
        
        # Show cache management
        print('\n🧹 Cache Management:')
        
        # Clear specific cache
        short_cache_client.clear_cache()
        print('   Cleared short TTL cache')
        
        cleared_stats = short_cache_client.get_cache_stats()
        print(f'   Short cache size after clear: {cleared_stats["size"]}')
        
    finally:
        short_cache_client.close()
        long_cache_client.close()


def demonstrate_cache_patterns():
    """Cache usage patterns"""
    print('\n🎯 Cache Usage Patterns')
    print('======================')
    
    with MnemogramClient(
        os.getenv('MNEMOGRAM_API_KEY'),
        cache=True,
        cache_ttl=300,
        cache_max_entries=100
    ) as client:
        
        # Pattern 1: Pre-warming cache with common queries
        print('🔥 Pre-warming cache with common queries...')
        common_queries = [
            'project requirements',
            'technical specifications', 
            'user authentication',
            'database schema',
            'API endpoints'
        ]
        
        for query in common_queries:
            try:
                client.recall(query)
            except Exception as e:
                print(f'   Warning: Could not cache "{query}": {e}')
        
        print(f'   Pre-warmed {len(common_queries)} common queries')
        
        # Pattern 2: Batch processing with cache benefits
        print('\n📦 Batch processing with cache optimization...')
        
        batch_queries = [
            'authentication methods',      # New query
            'project requirements',        # Should be cached
            'security protocols',          # New query  
            'database schema',            # Should be cached
            'testing strategies'           # New query
        ]
        
        cache_hits = 0
        batch_start_time = time.time()
        
        for i, query in enumerate(batch_queries):
            query_start_time = time.time()
            client.recall(query)
            query_time = time.time() - query_start_time
            
            # Assume queries under 0.05s are likely cached
            if query_time < 0.05:
                cache_hits += 1
                print(f'   {i + 1}. "{query}" ({query_time:.3f}s) ✅ CACHED')
            else:
                print(f'   {i + 1}. "{query}" ({query_time:.3f}s) 🌐 API')
        
        batch_time = time.time() - batch_start_time
        print(f'📊 Batch completed in {batch_time:.3f}s with {cache_hits}/{len(batch_queries)} cache hits')
        
        # Pattern 3: Cache invalidation strategy
        print('\n🔄 Cache Invalidation Strategy...')
        print('   Scenario: New content added, need to refresh relevant caches')
        
        # Simulate adding new content
        new_content = """
# New Feature: Advanced Search

## Overview
We've added advanced search capabilities with filters and sorting options.

## Features
- Semantic search with embeddings
- Filter by content type and date
- Sort by relevance or chronological order
- Real-time search suggestions

## Implementation
Uses vector similarity search with FAISS indexing for fast retrieval.
        """.strip()
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as temp_file:
            temp_file.write(new_content)
            temp_file_path = temp_file.name
        
        print('📤 Adding new content (this invalidates related caches)...')
        
        try:
            memory = client.ingest(
                'Advanced Search Feature Documentation',
                'Documentation for new advanced search capabilities',
                temp_file_path
            )
            
            print(f'   ✅ Added memory: {memory.id}')
            
            # Clear cache to ensure fresh results include new content
            client.clear_cache()
            print('   🧹 Cleared cache to ensure fresh results')
            
            # Now subsequent searches will include the new content
            print('   🔍 Searching with fresh cache...')
            fresh_results = client.recall('search features capabilities')
            print(f'   Found {len(fresh_results)} results (including new content)')
            
        except Exception as e:
            print(f'   Error: {e}')
        finally:
            if os.path.exists(temp_file_path):
                os.unlink(temp_file_path)


def demonstrate_custom_cache_logic():
    """Custom cache logic implementation"""
    print('\n🔧 Custom Cache Logic')
    print('=====================')
    
    # Example of custom cache implementation using TTLCache directly
    custom_cache = TTLCache(max_entries=50, default_ttl=600)  # 10 minutes
    
    with MnemogramClient(os.getenv('MNEMOGRAM_API_KEY')) as client:
        
        def cached_recall(query: str, limit: int = 5):
            """Custom caching wrapper"""
            cache_key = f"recall:{query}:{limit}"
            
            # Check cache first
            cached = custom_cache.get(cache_key)
            if cached is not None:
                print(f'   📋 Cache hit for: "{query}"')
                return cached
            
            # Not cached, make API call
            print(f'   🌐 API call for: "{query}"')
            result = client.recall(query)
            
            # Store in cache
            custom_cache.set(cache_key, result)
            
            return result
        
        print('🔍 Using custom cache wrapper...')
        
        # First call - will hit API
        cached_recall('custom caching example')
        
        # Second call - will use cache
        cached_recall('custom caching example')
        
        print(f'📊 Custom cache size: {custom_cache.size()} entries')
        
        # Demonstrate TTL expiration
        print('\n⏰ Cache expiration example...')
        print('   (In production, entries would expire after 10 minutes)')
        
        # Manual cleanup
        custom_cache.clear()
        print('   🧹 Custom cache cleared')


def main():
    """Run all caching examples"""
    print('💾 Caching Configuration Examples')
    print('==================================\n')
    
    api_key = os.getenv('MNEMOGRAM_API_KEY')
    if not api_key:
        print("❌ Please set MNEMOGRAM_API_KEY environment variable")
        return
    
    try:
        # Run all caching examples
        demonstrate_basic_caching()
        demonstrate_advanced_caching()
        demonstrate_cache_patterns()
        demonstrate_custom_cache_logic()
        
        print('\n✅ All caching examples completed!')
        print('\n💡 Key Takeaways:')
        print('   • Enable caching for read-heavy workloads')
        print('   • Use shorter TTL for dynamic content')
        print('   • Use longer TTL for stable reference data')
        print('   • Clear cache after adding new content')
        print('   • Monitor cache hit rates for optimization')
        
    except Exception as error:
        print(f'❌ Error: {error}')


if __name__ == '__main__':
    main()
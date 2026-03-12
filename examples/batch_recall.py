#!/usr/bin/env python3
"""
Batch Recall Operations

This example demonstrates efficient batch processing of multiple queries
using asyncio-style concurrent processing and optimization strategies.
"""

import asyncio
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from mnemogram import MnemogramClient


@dataclass
class BatchQuery:
    """Represents a query in a batch operation"""

    id: str
    query: str
    limit: Optional[int] = 5
    priority: str = "medium"  # high, medium, low


@dataclass
class BatchResult:
    """Result from processing a batch query"""

    id: str
    query: str
    results: List[Any]
    duration: float
    cached: bool = False
    error: Optional[str] = None


class BatchQueryProcessor:
    """Processes queries in batches with concurrency control"""

    def __init__(self, api_key: str, concurrent_limit: int = 5):
        self.api_key = api_key
        self.concurrent_limit = concurrent_limit

    def process_batch(self, queries: List[BatchQuery]) -> List[BatchResult]:
        """Process a batch of queries with concurrency control"""
        print(
            f"🚀 Processing {len(queries)} queries with max {self.concurrent_limit} concurrent requests"
        )

        results = []

        # Process queries in batches to respect rate limits
        for i in range(0, len(queries), self.concurrent_limit):
            batch = queries[i : i + self.concurrent_limit]
            batch_num = i // self.concurrent_limit + 1
            total_batches = (
                len(queries) + self.concurrent_limit - 1
            ) // self.concurrent_limit

            print(
                f"   📦 Processing batch {batch_num}/{total_batches} ({len(batch)} queries)"
            )

            # Process batch concurrently
            batch_results = self._process_concurrent_batch(batch)
            results.extend(batch_results)

            # Rate limiting - small delay between batches
            if i + self.concurrent_limit < len(queries):
                time.sleep(0.1)

        return results

    def _process_concurrent_batch(self, batch: List[BatchQuery]) -> List[BatchResult]:
        """Process a batch of queries concurrently"""
        results = []

        with ThreadPoolExecutor(max_workers=len(batch)) as executor:
            # Submit all queries to executor
            future_to_query = {}
            for query in batch:
                future = executor.submit(self._process_single_query, query)
                future_to_query[future] = query

            # Collect results as they complete
            for future in as_completed(future_to_query):
                result = future.result()
                results.append(result)

        return results

    def _process_single_query(self, query: BatchQuery) -> BatchResult:
        """Process a single query"""
        start_time = time.time()

        try:
            with MnemogramClient(self.api_key, cache=True) as client:
                results = client.recall(query.query)[: query.limit or 5]

                duration = time.time() - start_time

                return BatchResult(
                    id=query.id,
                    query=query.query,
                    results=results,
                    duration=duration,
                    cached=duration < 0.05,  # Heuristic for cached responses
                )

        except Exception as error:
            return BatchResult(
                id=query.id,
                query=query.query,
                results=[],
                duration=time.time() - start_time,
                error=str(error),
            )


def demonstrate_basic_batch_processing():
    """Basic batch processing example"""
    print("\n📊 Basic Batch Processing")
    print("=========================")

    processor = BatchQueryProcessor(os.getenv("MNEMOGRAM_API_KEY"), concurrent_limit=3)

    # Define a batch of related queries
    queries = [
        BatchQuery(id="q1", query="machine learning algorithms", limit=3),
        BatchQuery(id="q2", query="neural network architectures", limit=3),
        BatchQuery(id="q3", query="data preprocessing techniques", limit=3),
        BatchQuery(id="q4", query="model evaluation metrics", limit=3),
        BatchQuery(id="q5", query="feature engineering methods", limit=3),
        BatchQuery(id="q6", query="hyperparameter optimization", limit=3),
    ]

    start_time = time.time()
    results = processor.process_batch(queries)
    total_time = time.time() - start_time

    print(f"\n📊 Batch Results (completed in {total_time:.3f}s):")
    print("=" * 48)

    total_results = 0
    cached_queries = 0
    error_count = 0

    for result in results:
        if result.error:
            print(f'❌ {result.id}: "{result.query}" - Error: {result.error}')
            error_count += 1
        else:
            cache_indicator = "📋" if result.cached else "🌐"
            print(
                f'{cache_indicator} {result.id}: "{result.query}" ({result.duration:.3f}s)'
            )
            print(f"   └─ {len(result.results)} results found")

            total_results += len(result.results)
            if result.cached:
                cached_queries += 1

            # Show top result
            if result.results:
                top_result = result.results[0]
                content_preview = (
                    top_result.content[:80]
                    if hasattr(top_result, "content")
                    else str(top_result)[:80]
                )
                score = getattr(top_result, "score", 0)
                print(f'      "{content_preview}..." (score: {score:.3f})')
        print()

    successful_queries = len(results) - error_count
    print(f"📈 Summary:")
    print(f"   Total results: {total_results}")
    print(f"   Cached queries: {cached_queries}/{successful_queries}")
    print(f"   Errors: {error_count}")
    print(f"   Average time per query: {total_time / len(queries):.3f}s")


def demonstrate_priority_batching():
    """Priority-based batching example"""
    print("\n🎯 Priority-Based Batching")
    print("==========================")

    processor = BatchQueryProcessor(os.getenv("MNEMOGRAM_API_KEY"), concurrent_limit=4)

    # Mix of high, medium, and low priority queries
    queries = [
        BatchQuery(
            id="urgent1",
            query="critical system error debugging",
            priority="high",
            limit=5,
        ),
        BatchQuery(
            id="urgent2",
            query="production database optimization",
            priority="high",
            limit=5,
        ),
        BatchQuery(
            id="normal1",
            query="user interface improvements",
            priority="medium",
            limit=3,
        ),
        BatchQuery(
            id="normal2", query="code review best practices", priority="medium", limit=3
        ),
        BatchQuery(
            id="normal3", query="documentation standards", priority="medium", limit=3
        ),
        BatchQuery(
            id="background1",
            query="historical project analysis",
            priority="low",
            limit=2,
        ),
        BatchQuery(
            id="background2", query="market research trends", priority="low", limit=2
        ),
    ]

    # Sort by priority
    priority_order = {"high": 1, "medium": 2, "low": 3}
    sorted_queries = sorted(queries, key=lambda q: priority_order[q.priority])

    print("🔄 Processing queries by priority order...")
    results = processor.process_batch(sorted_queries)

    # Group results by priority
    results_by_priority = {}
    for result in results:
        original_query = next(q for q in queries if q.id == result.id)
        priority = original_query.priority
        if priority not in results_by_priority:
            results_by_priority[priority] = []
        results_by_priority[priority].append(result)

    for priority in ["high", "medium", "low"]:
        if priority in results_by_priority:
            print(f"\n🔥 {priority.upper()} Priority Results:")
            for result in results_by_priority[priority]:
                status = "❌" if result.error else "✅"
                cache = "📋" if result.cached else "🌐"
                print(f"   {status} {cache} {result.query} ({result.duration:.3f}s)")
                if not result.error:
                    print(f"      └─ {len(result.results)} results")


def demonstrate_error_handling():
    """Error handling in batch operations"""
    print("\n🛠️ Error Handling in Batch Operations")
    print("======================================")

    processor = BatchQueryProcessor(os.getenv("MNEMOGRAM_API_KEY"), concurrent_limit=2)

    # Include some queries that might fail or have issues
    queries = [
        BatchQuery(id="good1", query="valid search query", limit=3),
        BatchQuery(id="empty1", query="", limit=3),  # Empty query
        BatchQuery(id="good2", query="another valid query", limit=3),
        BatchQuery(id="toolong", query="x" * 1000, limit=3),  # Very long query
        BatchQuery(id="good3", query="final valid query", limit=3),
    ]

    print("🧪 Processing batch with potential error conditions...")
    results = processor.process_batch(queries)

    successful_results = [r for r in results if not r.error]
    failed_results = [r for r in results if r.error]

    print(f"\n📊 Error Handling Results:")
    print(f"   Successful: {len(successful_results)}/{len(results)}")
    print(f"   Failed: {len(failed_results)}/{len(results)}")

    if failed_results:
        print(f"\n❌ Failed Queries:")
        for result in failed_results:
            query_preview = result.query[:50] if result.query else "[empty query]"
            print(f'   {result.id}: "{query_preview}..."')
            print(f"      Error: {result.error}")

    if successful_results:
        print(f"\n✅ Successful Queries:")
        for result in successful_results:
            print(
                f"   {result.id}: {len(result.results)} results ({result.duration:.3f}s)"
            )

    print("\n💡 Batch processing continued despite individual failures!")


def demonstrate_memory_specific_batching():
    """Memory-specific batching example"""
    print("\n🎯 Memory-Specific Batching Simulation")
    print("======================================")

    # This would work better with actual memories, but we'll simulate the concept
    processor = BatchQueryProcessor(os.getenv("MNEMOGRAM_API_KEY"), concurrent_limit=3)

    print("📚 Simulating memory-specific queries...")
    print("(In a real scenario, you would specify memory IDs)")

    # Simulate different types of targeted queries
    queries = [
        BatchQuery(id="targeted1", query="technical specifications project", limit=3),
        BatchQuery(id="targeted2", query="implementation details code", limit=3),
        BatchQuery(id="broad1", query="project overview general", limit=3),
        BatchQuery(id="multi1", query="requirements analysis documentation", limit=4),
    ]

    print("\n🔍 Processing memory-specific queries...")
    results = processor.process_batch(queries)

    for result in results:
        if not result.error:
            query_type = "targeted" if "targeted" in result.id else "broad"
            scope = "specific memories" if query_type == "targeted" else "all memories"

            print(f'✅ "{result.query}" in {scope}:')
            print(f"   └─ {len(result.results)} results in {result.duration:.3f}s")

            # Show sample results
            if result.results:
                sample_results = result.results[:2]
                for i, res in enumerate(sample_results):
                    if hasattr(res, "memory_id"):
                        print(f"      Memory {res.memory_id}: {res.content[:40]}...")
            print()


def main():
    """Run batch recall examples"""
    print("⚡ Batch Recall Operations Examples")
    print("===================================")

    api_key = os.getenv("MNEMOGRAM_API_KEY")
    if not api_key:
        print("❌ Please set MNEMOGRAM_API_KEY environment variable")
        return

    try:
        demonstrate_basic_batch_processing()
        demonstrate_priority_batching()
        demonstrate_error_handling()
        demonstrate_memory_specific_batching()

        print("\n✅ All batch processing examples completed!")
        print("\n💡 Key Takeaways:")
        print("   • Use concurrent processing with rate limiting")
        print("   • Implement priority-based queuing for urgent queries")
        print("   • Handle errors gracefully without stopping the entire batch")
        print("   • Cache results to avoid redundant API calls")
        print("   • Monitor performance and adjust concurrency limits")

    except Exception as error:
        print(f"❌ Error: {error}")


if __name__ == "__main__":
    main()

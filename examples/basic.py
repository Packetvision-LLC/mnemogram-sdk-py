#!/usr/bin/env python3
"""
Basic Mnemogram SDK Usage

This example demonstrates:
- Initializing the client
- Ingesting a memory
- Searching within a memory  
- Searching across all memories (recall)
"""

import os
import tempfile
from mnemogram import MnemogramClient


def main():
    """Run basic Mnemogram SDK example"""
    
    # Initialize the client
    api_key = os.getenv('MNEMOGRAM_API_KEY')
    if not api_key:
        print("❌ Please set MNEMOGRAM_API_KEY environment variable")
        return
    
    try:
        print('🚀 Starting basic Mnemogram example...')
        
        with MnemogramClient(api_key) as client:
            # Create a sample document
            sample_doc = """
# Project Planning Document

## Overview
This document outlines the key requirements for our new AI-powered application.

## Requirements
1. User authentication system
2. Real-time data processing
3. Machine learning model integration
4. API rate limiting
5. Comprehensive logging

## Architecture
- Frontend: React with TypeScript
- Backend: Python with FastAPI
- Database: PostgreSQL
- Cache: Redis
- ML Models: scikit-learn and TensorFlow

## Timeline
- Phase 1: Authentication and basic UI (2 weeks)
- Phase 2: Data processing pipeline (3 weeks)
- Phase 3: ML integration (2 weeks)
- Phase 4: Testing and optimization (1 week)
            """.strip()
            
            # Write sample document to temporary file
            with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as temp_file:
                temp_file.write(sample_doc)
                temp_file_path = temp_file.name
            
            print('📄 Created sample document')
            
            # Ingest the document as a memory
            print('📤 Ingesting document...')
            memory = client.ingest(
                'Project Planning Document',
                'Contains project requirements, architecture, and timeline information',
                temp_file_path
            )
            
            print(f"✅ Memory created with ID: {memory.id}")
            print(f"   Status: {memory.status}")
            print(f"   Size: {memory.size} bytes")
            
            # Clean up temp file
            os.unlink(temp_file_path)
            
            # Wait a moment for processing (in production, check status)
            print('⏳ Waiting for processing...')
            import time
            time.sleep(3)
            
            # Search within the specific memory
            print('🔍 Searching within the memory...')
            search_results = client.search(memory.id, 'authentication requirements')
            
            print(f"\n📊 Search Results ({len(search_results)} found):")
            for i, result in enumerate(search_results[:5]):
                print(f"\n{i + 1}. Score: {result.score:.3f}")
                print(f"   Content: {result.content[:100]}...")
            
            # Use recall to search across all memories
            print('\n🧠 Using recall to search all memories...')
            recall_results = client.recall('machine learning architecture')
            
            print(f"\n📊 Recall Results ({len(recall_results)} found):")
            for i, result in enumerate(recall_results[:3]):
                print(f"\n{i + 1}. Memory ID: {result.memory_id}")
                print(f"   Score: {result.score:.3f}")
                print(f"   Content: {result.content[:100]}...")
            
            # List all memories
            print('\n📋 Listing all memories...')
            memories = client.list_memories()
            print(f"\nYou have {len(memories)} memories:")
            for i, memory in enumerate(memories):
                print(f"{i + 1}. {memory.name} ({memory.status}) - {memory.description}")
            
            # Get usage statistics
            print('\n📈 Usage Statistics:')
            usage = client.get_usage()
            print(f"Total memories: {usage.total_memories}")
            print(f"Storage used: {usage.total_storage_bytes / 1024:.2f} KB")
            print(f"Total requests: {usage.total_requests}")
            print(f"Current period requests: {usage.current_period_requests}")
            
            print('\n✅ Example completed successfully!')
    
    except Exception as error:
        print(f'❌ Error: {error}')


if __name__ == '__main__':
    main()
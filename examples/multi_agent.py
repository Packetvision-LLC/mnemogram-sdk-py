#!/usr/bin/env python3
"""
Multi-Agent Memory Sharing

This example demonstrates how multiple agents can share memories
and build upon each other's knowledge.
"""

import os
import tempfile
import time
from dataclasses import dataclass
from typing import List, Dict, Any
from mnemogram import MnemogramClient


@dataclass
class AgentConfig:
    """Configuration for an agent"""
    name: str
    role: str
    api_key: str


@dataclass 
class AgentContext:
    """Runtime context for an agent"""
    name: str
    client: MnemogramClient
    role: str
    memories: List[str]  # Memory IDs this agent has created


def initialize_agents() -> Dict[str, AgentContext]:
    """Initialize agent contexts"""
    api_key = os.getenv('MNEMOGRAM_API_KEY')
    if not api_key:
        raise ValueError("Please set MNEMOGRAM_API_KEY environment variable")
    
    # Agent configurations
    agents = {
        'researcher': AgentConfig(
            name='ResearchAgent',
            role='Research and information gathering',
            api_key=api_key
        ),
        'analyst': AgentConfig(
            name='AnalysisAgent', 
            role='Data analysis and insights',
            api_key=api_key  # In practice, might have different keys
        ),
        'writer': AgentConfig(
            name='WriterAgent',
            role='Content creation and documentation',
            api_key=api_key
        )
    }
    
    contexts = {}
    for key, config in agents.items():
        contexts[key] = AgentContext(
            name=config.name,
            client=MnemogramClient(config.api_key, cache=True),
            role=config.role,
            memories=[]
        )
    
    return contexts


def researcher_gathers_data(agent: AgentContext) -> None:
    """Researcher agent gathers market data"""
    print(f"\n🔬 {agent.name} - Gathering market research data...")
    
    market_data = """
# AI Market Research Report 2024

## Market Size
The global AI market was valued at $454.12 billion in 2023 and is expected to grow at a CAGR of 19.1% from 2023 to 2030.

## Key Segments
1. Machine Learning: $31.36 billion (2023)
2. Natural Language Processing: $18.04 billion (2023)  
3. Computer Vision: $15.12 billion (2023)
4. Robotics: $11.98 billion (2023)

## Leading Companies
- Microsoft: $13.4 billion AI revenue
- Google: $11.2 billion AI revenue
- Amazon: $9.8 billion AI revenue
- IBM: $3.1 billion AI revenue

## Growth Drivers
- Increased enterprise adoption
- Advancements in deep learning
- Cloud computing infrastructure
- Government investments in AI research
    """.strip()
    
    # Create temporary file and ingest
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as temp_file:
        temp_file.write(market_data)
        temp_file_path = temp_file.name
    
    try:
        memory = agent.client.ingest(
            'AI Market Research 2024',
            'Comprehensive market analysis including size, segments, and key players',
            temp_file_path
        )
        
        agent.memories.append(memory.id)
        print(f"   ✅ Created memory: {memory.id}")
        
    finally:
        os.unlink(temp_file_path)


def analyst_analyzes_data(agent: AgentContext, all_agents: Dict[str, AgentContext]) -> None:
    """Analyst agent analyzes the research data"""
    print(f"\n📊 {agent.name} - Analyzing market trends...")
    
    # First, discover what research data is available
    insights = agent.client.recall('AI market growth trends revenue')
    
    print(f"   Found {len(insights)} relevant data points")
    
    # Create analysis based on discovered data
    analysis = """
# AI Market Analysis & Insights

## Key Findings from Research
Based on comprehensive market research, several critical trends emerge:

## Growth Analysis
The 19.1% CAGR indicates explosive growth, driven by:
- Enterprise digital transformation
- Increased computational power availability
- Mature cloud infrastructure
- Government AI initiatives

## Competitive Landscape
Top tier dominance by Microsoft ($13.4B), Google ($11.2B), and Amazon ($9.8B) suggests:
- Market consolidation around cloud giants
- Barrier to entry increasing for new players
- Significant R&D investment requirements

## Strategic Recommendations
1. Focus on niche specialized applications
2. Partner with major cloud providers
3. Invest heavily in talent acquisition
4. Consider vertical-specific solutions

## Risk Factors
- Potential regulation changes
- Talent shortage in AI/ML expertise
- High infrastructure costs
- Market saturation in some segments
    """.strip()
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as temp_file:
        temp_file.write(analysis)
        temp_file_path = temp_file.name
    
    try:
        memory = agent.client.ingest(
            'AI Market Analysis & Strategic Insights',
            'In-depth analysis of market trends with strategic recommendations',
            temp_file_path
        )
        
        agent.memories.append(memory.id)
        print(f"   ✅ Created analysis memory: {memory.id}")
        
        # Show how analysis builds on research
        research_context = insights[:2]
        print('   📈 Analysis built upon:')
        for result in research_context:
            print(f"     - Memory {result.memory_id}: {result.content[:60]}...")
        
    finally:
        os.unlink(temp_file_path)


def writer_creates_content(agent: AgentContext) -> None:
    """Writer agent creates executive summary"""
    print(f"\n📝 {agent.name} - Creating executive summary...")
    
    # Gather insights from both research and analysis
    all_insights = agent.client.recall('AI market strategic recommendations executive summary')
    
    print(f"   Incorporating {len(all_insights)} data sources")
    
    executive_summary = """
# Executive Summary: AI Market Opportunity

## Overview
The artificial intelligence market presents unprecedented growth opportunities, with the global market reaching $454.12 billion in 2023 and projected 19.1% CAGR through 2030.

## Strategic Position
Our analysis reveals three key strategic opportunities:

### 1. Market Dynamics
- Explosive growth phase with strong fundamentals
- Enterprise adoption accelerating across all sectors
- Cloud infrastructure enabling rapid deployment

### 2. Competitive Landscape  
- Consolidation around major cloud providers
- Microsoft, Google, Amazon capturing majority market share
- Significant opportunities in specialized verticals

### 3. Investment Priorities
Based on comprehensive market analysis:
- Focus on niche AI applications with high barriers to entry
- Strategic partnerships with cloud infrastructure providers
- Heavy investment in AI/ML talent acquisition
- Vertical-specific solutions development

## Financial Projections
Conservative estimates suggest 15-20% annual growth achievable through focused execution of recommended strategies.

## Risk Assessment
Primary risks include regulatory changes, talent shortage, and market saturation in commoditized segments.

## Recommendations
Immediate action required on talent acquisition and cloud partnership establishment to capitalize on market timing.
    """.strip()
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as temp_file:
        temp_file.write(executive_summary)
        temp_file_path = temp_file.name
    
    try:
        memory = agent.client.ingest(
            'AI Market Executive Summary',
            'Executive summary combining research data and strategic analysis',
            temp_file_path
        )
        
        agent.memories.append(memory.id)
        print(f"   ✅ Created executive summary: {memory.id}")
        
        # Show synthesis of multiple sources
        source_memory_ids = set(result.memory_id for result in all_insights)
        print('   📋 Summary synthesized from:')
        for memory_id in list(source_memory_ids)[:3]:
            print(f"     - Memory {memory_id}")
        
    finally:
        os.unlink(temp_file_path)


def demonstrate_knowledge_sharing(agents: Dict[str, AgentContext]) -> None:
    """Show how each agent can access collective knowledge"""
    print('\n🧠 Demonstrating shared knowledge access...')
    
    # Each agent can access the collective knowledge
    for key, agent in agents.items():
        print(f"\n{agent.name} searching for 'strategic recommendations':")
        
        results = agent.client.recall('strategic recommendations AI market')[:3]
        
        for i, result in enumerate(results):
            print(f"  {i + 1}. Memory {result.memory_id} (score: {result.score:.3f})")
            print(f"     \"{result.content[:80]}...\"")


def show_collective_memories(agents: Dict[str, AgentContext]) -> None:
    """Show the collective memory summary"""
    print('\n📚 Collective Memory Summary:')
    
    # Use one client to list all memories (they're shared across the account)
    all_memories = list(agents.values())[0].client.list_memories()
    
    print(f"\nTotal memories created: {len(all_memories)}")
    for i, memory in enumerate(all_memories):
        print(f"{i + 1}. {memory.name}")
        print(f"   {memory.description}")
        print(f"   Status: {memory.status}, Created: {memory.created_at}")
        print('')
    
    # Show memory ownership tracking
    print('Memory creation by agent:')
    for key, agent in agents.items():
        print(f"  {agent.name}: {len(agent.memories)} memories")


def main():
    """Run multi-agent memory sharing example"""
    print('🤖 Multi-Agent Memory Sharing Example\n')
    
    try:
        # Initialize all agents
        agent_contexts = initialize_agents()
        
        # Simulate collaborative workflow
        print('🔄 Starting collaborative workflow...')
        
        # Step 1: Researcher gathers data
        researcher_gathers_data(agent_contexts['researcher'])
        
        # Wait for processing
        time.sleep(2)
        
        # Step 2: Analyst analyzes the research
        analyst_analyzes_data(agent_contexts['analyst'], agent_contexts)
        
        # Wait for processing
        time.sleep(2)
        
        # Step 3: Writer creates executive summary
        writer_creates_content(agent_contexts['writer'])
        
        # Wait for processing
        time.sleep(2)
        
        # Step 4: Demonstrate knowledge sharing
        demonstrate_knowledge_sharing(agent_contexts)
        
        # Step 5: Show collective memories
        show_collective_memories(agent_contexts)
        
        print('\n✅ Multi-agent collaboration completed successfully!')
        print('\n💡 Key Takeaway: Each agent contributed specialized knowledge,')
        print('   and all agents can access the collective intelligence.')
        
        # Cleanup - close all clients
        for agent in agent_contexts.values():
            agent.client.close()
        
    except Exception as error:
        print(f'❌ Error: {error}')


if __name__ == '__main__':
    main()
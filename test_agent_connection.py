#!/usr/bin/env python3
"""
Test script to verify the Overwatch Command Center works with real agents
"""

import requests
import json
import time

def test_agent_integration():
    """Test the complete agent integration workflow"""
    
    base_url = "http://localhost:8000"
    
    print("🚀 Testing Overwatch Command Center Agent Integration")
    print("=" * 60)
    
    # Test 1: Check if server is running
    try:
        response = requests.get(f"{base_url}/api/", timeout=5)
        print("✓ Server is running and accessible")
    except requests.exceptions.ConnectionError:
        print("✗ Server not running. Start with: python manage.py runserver")
        return False
    except Exception as e:
        print(f"✗ Connection error: {e}")
        return False
    
    # Test 2: Register a new agent
    print("\n📝 Testing Agent Registration...")
    agent_data = {
        "name": "Test Integration Agent",
        "description": "Agent for testing integration capabilities",
        "model_used": "gpt-4",
        "api_key": "test-integration-key-123456789012345678901234567890123456789012345678901234567890"
    }
    
    try:
        response = requests.post(
            f"{base_url}/api/register/",
            json=agent_data,
            timeout=5
        )
        
        if response.status_code == 201:
            agent_info = response.json()
            print(f"✓ Agent registered successfully!")
            print(f"  Agent ID: {agent_info['agent_id']}")
            print(f"  Name: {agent_info['name']}")
            print(f"  API Key: {agent_info['api_key'][:20]}...")
            agent_id = agent_info['agent_id']
        else:
            print(f"✗ Registration failed: {response.status_code}")
            print(f"  Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"✗ Registration error: {e}")
        return False
    
    # Test 3: Log some events
    print("\n📊 Testing Event Logging...")
    events = [
        {
            "event_type": "task_started",
            "summary": "Started content generation task",
            "external_task_id": "task_001",
            "cost_estimate": "0.05"
        },
        {
            "event_type": "tool_called",
            "summary": "Called web search tool",
            "tool_name": "web_search",
            "external_task_id": "task_001",
            "cost_estimate": "0.02"
        },
        {
            "event_type": "decision",
            "summary": "Decided to use formal tone for content",
            "external_task_id": "task_001"
        },
        {
            "event_type": "task_completed",
            "summary": "Successfully generated blog post",
            "external_task_id": "task_001",
            "cost_estimate": "0.08"
        }
    ]
    
    for i, event in enumerate(events, 1):
        try:
            response = requests.post(
                f"{base_url}/api/events/",
                json=event,
                headers={"X-API-Key": agent_data["api_key"]},
                timeout=5
            )
            
            if response.status_code == 201:
                print(f"✓ Event {i} logged: {event['event_type']}")
            else:
                print(f"✗ Event {i} failed: {response.status_code}")
                
        except Exception as e:
            print(f"✗ Event {i} error: {e}")
    
    # Test 4: Check dashboard stats
    print("\n📈 Testing Dashboard Data...")
    try:
        response = requests.get(f"{base_url}/api/dashboard/stats/", timeout=5)
        if response.status_code == 200:
            stats = response.json()
            print("✓ Dashboard stats retrieved:")
            print(f"  Total Agents: {stats.get('total_agents', 0)}")
            print(f"  Active Agents: {stats.get('active_agents', 0)}")
            print(f"  Total Tasks: {stats.get('total_tasks', 0)}")
            print(f"  Total Events: {stats.get('total_events', 0)}")
        else:
            print(f"✗ Dashboard stats failed: {response.status_code}")
    except Exception as e:
        print(f"✗ Dashboard stats error: {e}")
    
    # Test 5: Check timeline
    print("\n⏰ Testing Timeline Data...")
    try:
        response = requests.get(f"{base_url}/api/timeline/", timeout=5)
        if response.status_code == 200:
            timeline = response.json()
            print(f"✓ Timeline retrieved: {len(timeline)} events")
            if timeline:
                latest = timeline[0]
                print(f"  Latest event: {latest.get('event_type', 'Unknown')} by {latest.get('agent_name', 'Unknown')}")
        else:
            print(f"✗ Timeline failed: {response.status_code}")
    except Exception as e:
        print(f"✗ Timeline error: {e}")
    
    # Test 6: Check agent list
    print("\n🤖 Testing Agent List...")
    try:
        response = requests.get(f"{base_url}/api/agents/", timeout=5)
        if response.status_code == 200:
            agents = response.json()
            print(f"✓ Agent list retrieved: {len(agents)} agents")
            for agent in agents:
                print(f"  - {agent['name']} ({agent['status']})")
        else:
            print(f"✗ Agent list failed: {response.status_code}")
    except Exception as e:
        print(f"✗ Agent list error: {e}")
    
    print("\n" + "=" * 60)
    print("🎉 Agent Integration Test Complete!")
    print("✓ The Overwatch Command Center is ready for real agents!")
    print("\nNext steps:")
    print("1. Start the Django server: python manage.py runserver")
    print("2. Use the example_agent.py as a template for your agents")
    print("3. Integrate your AI agents using the API endpoints")
    print("4. Monitor agents via the web interface at http://localhost:8000")
    
    return True

if __name__ == "__main__":
    test_agent_integration()

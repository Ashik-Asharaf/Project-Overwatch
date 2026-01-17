#!/usr/bin/env python3
"""
Quick setup script to create a test agent and demonstrate the communication
"""

import requests
import json

def create_test_agent():
    """Create a test agent via the web interface"""
    
    # Command center URL
    base_url = "http://localhost:8000"
    
    # Agent data
    agent_data = {
        "name": "Test Content Agent",
        "description": "AI agent for content creation and analysis",
        "model_used": "gpt-4",
        "api_key": "test-agent-key-12345",
        "platform": "openai"
    }
    
    print("🚀 Creating test agent...")
    
    try:
        # Register the agent
        response = requests.post(
            f"{base_url}/api/register/",
            json=agent_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 201:
            result = response.json()
            print(f"✅ Agent created successfully!")
            print(f"   Agent ID: {result['agent_id']}")
            print(f"   Name: {result['name']}")
            print(f"   API Key: {result['api_key']}")
            print(f"   Status: {result['status']}")
            print(f"\n📊 View your agent at: {base_url}/agents/")
            return result
        else:
            print(f"❌ Failed to create agent: {response.text}")
            return None
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to command center.")
        print("💡 Make sure the Django server is running: python manage.py runserver")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def log_sample_activity(agent_id, api_key):
    """Log some sample activity for the agent"""
    
    base_url = "http://localhost:8000"
    
    print(f"\n📝 Logging sample activity for agent {agent_id}...")
    
    activities = [
        {
            "event_type": "task_started",
            "summary": "Started content creation task",
            "external_task_id": "content-001"
        },
        {
            "event_type": "decision",
            "summary": "Decided to use web search for research",
            "external_task_id": "content-001"
        },
        {
            "event_type": "tool_called",
            "summary": "Called web search tool",
            "tool_name": "web_search",
            "cost_estimate": 0.0045,
            "external_task_id": "content-001"
        },
        {
            "event_type": "tool_result",
            "summary": "Web search returned 10 relevant results",
            "tool_name": "web_search",
            "cost_estimate": 0.0045,
            "external_task_id": "content-001"
        },
        {
            "event_type": "task_completed",
            "summary": "Successfully created blog post content",
            "external_task_id": "content-001"
        }
    ]
    
    for activity in activities:
        try:
            response = requests.post(
                f"{base_url}/api/events/",
                headers={"X-API-Key": api_key},
                json=activity
            )
            
            if response.status_code == 201:
                print(f"✅ Logged: {activity['event_type']} - {activity['summary']}")
            else:
                print(f"❌ Failed to log {activity['event_type']}: {response.text}")
                
        except Exception as e:
            print(f"❌ Error logging activity: {e}")

def main():
    print("🎯 Overwatch Command Center - Quick Agent Setup")
    print("=" * 60)
    
    # Create test agent
    agent = create_test_agent()
    
    if agent:
        # Log some sample activity
        log_sample_activity(agent['agent_id'], agent['api_key'])
        
        print(f"\n🎉 Setup complete!")
        print(f"📊 Dashboard: http://localhost:8000/")
        print(f"🤖 Agents: http://localhost:8000/agents/")
        print(f"📈 Timeline: http://localhost:8000/agents/timeline/")
        print(f"\n💡 Run the example_agent.py script to see live updates!")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Example AI Agent that communicates with the Overwatch Command Center
This agent demonstrates how to register, log events, and update task status
"""

import requests
import time
import random
import json
from datetime import datetime

class OverwatchAgent:
    def __init__(self, name, description, model_used, api_key, command_center_url="http://localhost:8000"):
        self.name = name
        self.description = description
        self.model_used = model_used
        self.api_key = api_key
        self.base_url = command_center_url
        self.agent_id = None
        
    def register(self):
        """Register this agent with the command center"""
        try:
            response = requests.post(
                f"{self.base_url}/api/register/",
                json={
                    "name": self.name,
                    "description": self.description,
                    "model_used": self.model_used,
                    "api_key": self.api_key,
                    "platform": "custom"
                }
            )
            
            if response.status_code == 201:
                data = response.json()
                self.agent_id = data['agent_id']
                print(f"✅ Agent registered successfully! Agent ID: {self.agent_id}")
                return True
            else:
                print(f"❌ Registration failed: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Error registering agent: {e}")
            return False
    
    def log_event(self, event_type, summary, tool_name=None, cost_estimate=None, task_id=None):
        """Log an event to the command center"""
        try:
            payload = {
                "event_type": event_type,
                "summary": summary
            }
            
            if task_id:
                payload["external_task_id"] = task_id
            if tool_name:
                payload["tool_name"] = tool_name
            if cost_estimate is not None:
                payload["cost_estimate"] = cost_estimate
            
            response = requests.post(
                f"{self.base_url}/api/events/",
                headers={"X-API-Key": self.api_key},
                json=payload
            )
            
            if response.status_code == 201:
                event_data = response.json()
                print(f"📝 Event logged: {event_type} - {summary}")
                return event_data['event_id']
            else:
                print(f"❌ Failed to log event: {response.text}")
                return None
                
        except Exception as e:
            print(f"❌ Error logging event: {e}")
            return None
    
    def update_task(self, task_id, status, started_at=None, completed_at=None):
        """Update task status"""
        try:
            payload = {
                "external_task_id": task_id,
                "status": status
            }
            
            if started_at:
                payload["started_at"] = started_at
            if completed_at:
                payload["completed_at"] = completed_at
            
            response = requests.post(
                f"{self.base_url}/api/tasks/",
                headers={"X-API-Key": self.api_key},
                json=payload
            )
            
            if response.status_code == 200:
                print(f"📋 Task updated: {task_id} -> {status}")
                return True
            else:
                print(f"❌ Failed to update task: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Error updating task: {e}")
            return False
    
    def simulate_work(self, task_description):
        """Simulate a work task with multiple steps"""
        task_id = f"task-{int(time.time())}"
        print(f"\n🚀 Starting task: {task_description}")
        
        # Start the task
        self.update_task(task_id, "running", started_at=datetime.now().isoformat())
        self.log_event("task_started", f"Started task: {task_description}", task_id=task_id)
        
        # Simulate decision making
        time.sleep(1)
        decision = random.choice(["Use web search", "Use database", "Use calculation"])
        self.log_event("decision", f"Decided to: {decision}", task_id=task_id)
        
        # Simulate tool usage
        time.sleep(1)
        tools = ["web_search", "database_query", "calculator", "file_reader"]
        tool = random.choice(tools)
        cost = round(random.uniform(0.001, 0.01), 4)
        self.log_event("tool_called", f"Called {tool} tool", tool_name=tool, cost_estimate=cost, task_id=task_id)
        
        # Simulate tool result
        time.sleep(1)
        self.log_event("tool_result", f"Tool {tool} returned results", tool_name=tool, cost_estimate=cost, task_id=task_id)
        
        # Complete the task
        success = random.choice([True, True, True, False])  # 75% success rate
        if success:
            self.update_task(task_id, "success", completed_at=datetime.now().isoformat())
            self.log_event("task_completed", f"Successfully completed: {task_description}", task_id=task_id)
            print(f"✅ Task completed successfully!")
        else:
            self.update_task(task_id, "failed", completed_at=datetime.now().isoformat())
            self.log_event("task_failed", f"Failed to complete: {task_description}", task_id=task_id)
            print(f"❌ Task failed!")
        
        return success

def main():
    """Main function to run the demo agent"""
    print("🤖 Overwatch Agent Demo")
    print("=" * 50)
    
    # Create agent instance
    agent = OverwatchAgent(
        name="Demo Content Writer",
        description="AI agent that creates and analyzes content",
        model_used="gpt-4-demo",
        api_key="demo-agent-key-12345"
    )
    
    # Register the agent
    if not agent.register():
        print("❌ Failed to register agent. Make sure the command center is running.")
        return
    
    print(f"\n🎯 Agent '{agent.name}' is now connected to the command center!")
    print(f"📊 You can monitor this agent at: http://localhost:8000/agents/")
    
    # Simulate some work
    tasks = [
        "Write blog post about AI trends",
        "Analyze market data for Q1",
        "Create social media content",
        "Research competitor strategies",
        "Generate product descriptions"
    ]
    
    print("\n🔄 Simulating agent work...")
    print("Watch the dashboard at http://localhost:8000/ to see real-time updates!")
    
    try:
        for i, task in enumerate(tasks, 1):
            print(f"\n--- Task {i}/{len(tasks)} ---")
            success = agent.simulate_work(task)
            
            # Wait between tasks
            if i < len(tasks):
                wait_time = random.randint(2, 5)
                print(f"⏳ Waiting {wait_time} seconds before next task...")
                time.sleep(wait_time)
    
    except KeyboardInterrupt:
        print("\n👋 Agent stopped by user")
    
    print(f"\n✨ Demo completed! Check your command center dashboard to see all the activity.")

if __name__ == "__main__":
    main()

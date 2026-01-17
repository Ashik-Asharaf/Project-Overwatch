# 🤖 How to Add and Communicate with AI Agents

This guide shows you exactly how to add agents to your Overwatch Command Center and make them communicate with the system.

## 📋 Prerequisites

1. **Start your Django server**:
   ```bash
   cd Overwatch/Home
   python manage.py runserver
   ```

2. **Install required packages**:
   ```bash
   pip install requests
   ```

## 🚀 Method 1: Quick Demo (Recommended for Testing)

### Step 1: Run the Setup Script
```bash
cd c:/Users/HP/Desktop/Project-Overwatch
python setup_demo_agent.py
```

This will:
- Create a test agent automatically
- Log sample activity
- Show you where to view the results

### Step 2: View Your Agent
Open your browser and go to:
- **Dashboard**: http://localhost:8000/
- **Agent Fleet**: http://localhost:8000/agents/
- **Timeline**: http://localhost:8000/agents/timeline/

### Step 3: Run Live Demo Agent
```bash
python example_agent.py
```

This will show real-time updates in your dashboard as the agent works!

## 🔧 Method 2: Manual Agent Registration

### Step 1: Register via Web Interface
1. Go to http://localhost:8000/agents/
2. Click "+ Add New Agent"
3. Fill in the form:
   - **Name**: Your agent name
   - **Description**: What the agent does
   - **Model Used**: AI model (e.g., "gpt-4", "claude-3")
   - **API Key**: A secure key for authentication
   - **Platform**: Choose from dropdown

### Step 2: Register via API
```python
import requests

response = requests.post("http://localhost:8000/api/register/", json={
    "name": "My Custom Agent",
    "description": "An agent for data analysis",
    "model_used": "gpt-4",
    "api_key": "your-secure-api-key-here",
    "platform": "openai"
})

if response.status_code == 201:
    agent_data = response.json()
    print(f"Agent registered! ID: {agent_data['agent_id']}")
```

## 📡 How Agents Communicate

### Basic Communication Pattern

```python
import requests
import json

class MyAgent:
    def __init__(self, api_key, base_url="http://localhost:8000"):
        self.api_key = api_key
        self.base_url = base_url
    
    def log_event(self, event_type, summary, task_id=None, tool_name=None, cost=None):
        """Log any activity"""
        payload = {
            "event_type": event_type,
            "summary": summary
        }
        
        if task_id:
            payload["external_task_id"] = task_id
        if tool_name:
            payload["tool_name"] = tool_name
        if cost is not None:
            payload["cost_estimate"] = cost
        
        response = requests.post(
            f"{self.base_url}/api/events/",
            headers={"X-API-Key": self.api_key},
            json=payload
        )
        return response.status_code == 201
    
    def update_task(self, task_id, status):
        """Update task status"""
        response = requests.post(
            f"{self.base_url}/api/tasks/",
            headers={"X-API-Key": self.api_key},
            json={
                "external_task_id": task_id,
                "status": status
            }
        )
        return response.status_code == 200
```

### Event Types You Can Log

| Event Type | When to Use | Example |
|------------|-------------|---------|
| `task_started` | When beginning work | "Started analyzing customer data" |
| `decision` | When making choices | "Decided to use Python for analysis" |
| `tool_called` | When using external tools | "Called database query tool" |
| `tool_result` | When tool returns results | "Database returned 500 rows" |
| `task_completed` | When work succeeds | "Successfully generated report" |
| `task_failed` | When work fails | "Failed due to API timeout" |

### Complete Example: Real AI Agent

```python
import openai
import requests
from datetime import datetime

class OpenAIAgent:
    def __init__(self, openai_key, overwatch_api_key):
        self.openai_client = openai.OpenAI(api_key=openai_key)
        self.overwatch_key = overwatch_api_key
        self.base_url = "http://localhost:8000"
    
    def complete_task(self, prompt):
        """Complete a task and log everything"""
        task_id = f"openai-{int(datetime.now().timestamp())}"
        
        # Start task
        self._log_event("task_started", f"Starting task: {prompt[:50]}...", task_id)
        self._update_task(task_id, "running")
        
        try:
            # Make decision
            self._log_event("decision", "Using GPT-4 for text generation", task_id)
            
            # Call OpenAI (tool usage)
            response = self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=500
            )
            
            # Log tool call with cost
            cost = response.usage.total_tokens * 0.00003  # Approximate cost
            self._log_event("tool_called", "Called OpenAI API", 
                          tool_name="openai_gpt4", cost_estimate=cost, task_id=task_id)
            
            # Get result
            result = response.choices[0].message.content
            self._log_event("tool_result", f"Generated {len(result)} characters", 
                          tool_name="openai_gpt4", task_id=task_id)
            
            # Complete task
            self._update_task(task_id, "success")
            self._log_event("task_completed", "Task completed successfully", task_id)
            
            return result
            
        except Exception as e:
            self._update_task(task_id, "failed")
            self._log_event("task_failed", f"Task failed: {str(e)}", task_id)
            raise
    
    def _log_event(self, event_type, summary, task_id=None, tool_name=None, cost=None):
        """Helper method to log events"""
        payload = {"event_type": event_type, "summary": summary}
        if task_id: payload["external_task_id"] = task_id
        if tool_name: payload["tool_name"] = tool_name
        if cost is not None: payload["cost_estimate"] = cost
        
        requests.post(f"{self.base_url}/api/events/",
                     headers={"X-API-Key": self.overwatch_key},
                     json=payload)
    
    def _update_task(self, task_id, status):
        """Helper method to update tasks"""
        requests.post(f"{self.base_url}/api/tasks/",
                     headers={"X-API-Key": self.overwatch_key},
                     json={"external_task_id": task_id, "status": status})

# Usage
agent = OpenAIAgent(
    openai_key="your-openai-key",
    overwatch_api_key="your-overwatch-agent-key"
)

result = agent.complete_task("Write a poem about AI")
print(result)
```

## 🎯 Integration with Popular AI Platforms

### Claude Integration
```python
import anthropic

class ClaudeAgent:
    def __init__(self, claude_key, overwatch_key):
        self.client = anthropic.Anthropic(api_key=claude_key)
        self.overwatch_key = overwatch_key
        self.base_url = "http://localhost:8000"
    
    def process_with_claude(self, prompt):
        task_id = f"claude-{int(datetime.now().timestamp())}"
        
        # Log start
        self._log_event("task_started", f"Processing with Claude: {prompt[:50]}...", task_id)
        
        try:
            response = self.client.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=1000,
                messages=[{"role": "user", "content": prompt}]
            )
            
            result = response.content[0].text
            self._log_event("task_completed", f"Claude processed successfully", task_id)
            return result
            
        except Exception as e:
            self._log_event("task_failed", f"Claude error: {str(e)}", task_id)
            raise
```

### Custom Agent Integration
```python
class CustomAIAgent:
    """Template for your own AI agent"""
    
    def __init__(self, api_key, overwatch_key):
        self.api_key = api_key
        self.overwatch_key = overwatch_key
        self.base_url = "http://localhost:8000"
    
    def run_workflow(self, input_data):
        """Main workflow method"""
        task_id = f"custom-{int(datetime.now().timestamp())}"
        
        # 1. Log task start
        self._log_event("task_started", f"Processing {type(input_data).__name__}", task_id)
        
        # 2. Make decisions
        if self._should_use_database(input_data):
            self._log_event("decision", "Using database for processing", task_id)
            result = self._process_with_database(input_data, task_id)
        else:
            self._log_event("decision", "Using local processing", task_id)
            result = self._process_locally(input_data, task_id)
        
        # 3. Log completion
        self._log_event("task_completed", f"Processed {len(result)} items", task_id)
        return result
    
    def _process_with_database(self, data, task_id):
        """Example database processing"""
        self._log_event("tool_called", "Querying database", 
                       tool_name="database_query", task_id=task_id)
        
        # Your database logic here
        results = self._query_database(data)
        
        self._log_event("tool_result", f"Database returned {len(results)} results", 
                       tool_name="database_query", task_id=task_id)
        return results
    
    # Add your custom methods...
```

## 📊 Monitoring Your Agents

Once your agents are running, you can monitor them:

1. **Dashboard** (http://localhost:8000/) - Overview of all activity
2. **Agent Fleet** (http://localhost:8000/agents/) - Manage individual agents
3. **Timeline** (http://localhost:8000/agents/timeline/) - Real-time activity feed

### Real-time Updates
The dashboard automatically refreshes every 30 seconds, showing:
- Active agent count
- Tasks completed today
- Failure rates
- Cost tracking
- System alerts

## 🔍 Troubleshooting

### Agent Not Showing Up
- Check the Django server is running
- Verify API key is correct
- Check network connectivity

### Events Not Logging
- Ensure API key is sent in `X-API-Key` header
- Check event type is valid (see table above)
- Verify JSON payload format

### Dashboard Not Updating
- Refresh the page manually
- Check browser console for errors
- Verify API endpoints are accessible

## 🎉 Next Steps

1. **Run the demo**: `python setup_demo_agent.py`
2. **Try the live agent**: `python example_agent.py`
3. **Create your own agent** using the templates above
4. **Monitor everything** at http://localhost:8000/

Your AI Command Center is now ready to manage multiple agents across different platforms! 🚀

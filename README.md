# AI Command Center - Overwatch

A comprehensive Django-based command center for monitoring and managing multiple AI agents across different platforms.

## Features

### 🎯 Core Capabilities
- **Multi-Agent Management**: Register, monitor, and control AI agents from various platforms
- **Real-time Monitoring**: Live dashboard with auto-refreshing metrics and alerts
- **Activity Timeline**: Detailed event tracking with filtering capabilities
- **Cost Tracking**: Monitor API costs and set up alerts for threshold breaches
- **Task Management**: Track task execution, success rates, and failure patterns

### 🛠 Technical Features
- **RESTful API**: Complete API for external agent integration
- **Authentication**: Secure API key-based authentication for agents
- **Responsive UI**: Modern dark-themed interface with mobile support
- **Real-time Updates**: Auto-refreshing data without page reloads
- **Search & Filtering**: Advanced filtering for agents and events

## Architecture

### Models
- **Agent**: Represents an AI agent with platform, model, and status
- **Task**: Tracks individual tasks executed by agents
- **Event**: Logs all agent activities (decisions, tool calls, results)
- **DailyReport**: Aggregated daily statistics and summaries

### API Endpoints

#### Agent Management
- `POST /api/register/` - Register new agent
- `POST /api/auth/` - Authenticate agent
- `GET /api/agents/` - List all agents
- `GET /api/agents/{id}/` - Get agent details
- `POST /api/agents/{id}/status/` - Update agent status

#### Task & Event Logging
- `POST /api/tasks/` - Create/update task
- `POST /api/events/` - Log agent event

#### Analytics
- `GET /api/dashboard/stats/` - Dashboard statistics
- `GET /api/timeline/` - Activity timeline
- `GET /api/timeline/{agent_id}/` - Agent-specific timeline

## Quick Start

### 1. Setup Environment
```bash
cd Overwatch/Home
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Database Setup
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

### 3. Run Development Server
```bash
python manage.py runserver
```

Visit `http://localhost:8000` to access the command center.

## Agent Integration

### Registration Example
```bash
curl -X POST http://localhost:8000/api/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Content Writer",
    "description": "AI agent for content creation",
    "model_used": "gpt-4",
    "api_key": "your-secure-api-key",
    "platform": "openai"
  }'
```

### Task Logging Example
```bash
curl -X POST http://localhost:8000/api/tasks/ \
  -H "X-API-Key: your-secure-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "external_task_id": "task-123",
    "status": "running",
    "started_at": "2024-01-17T10:00:00Z"
  }'
```

### Event Logging Example
```bash
curl -X POST http://localhost:8000/api/events/ \
  -H "X-API-Key: your-secure-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "external_task_id": "task-123",
    "event_type": "tool_called",
    "summary": "Used web search to find latest trends",
    "tool_name": "web_search",
    "cost_estimate": 0.0045
  }'
```

## Platform Integration

### OpenAI Integration
```python
import requests

class OpenAIAgent:
    def __init__(self, api_key, command_center_url):
        self.api_key = api_key
        self.base_url = command_center_url
    
    def log_event(self, event_type, summary, tool_name=None, cost=None):
        requests.post(f"{self.base_url}/api/events/", 
                     headers={"X-API-Key": self.api_key},
                     json={
                         "event_type": event_type,
                         "summary": summary,
                         "tool_name": tool_name,
                         "cost_estimate": cost
                     })
    
    def update_task(self, task_id, status):
        requests.post(f"{self.base_url}/api/tasks/",
                     headers={"X-API-Key": self.api_key},
                     json={
                         "external_task_id": task_id,
                         "status": status
                     })
```

### Claude Integration
```python
import anthropic
import requests

class ClaudeAgent:
    def __init__(self, api_key, command_center_url):
        self.api_key = api_key
        self.base_url = command_center_url
        self.client = anthropic.Anthropic(api_key=api_key)
    
    def run_task(self, prompt):
        # Log task start
        task_id = f"claude-{int(time.time())}"
        self.update_task(task_id, "running")
        
        try:
            response = self.client.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=1000,
                messages=[{"role": "user", "content": prompt}]
            )
            
            # Log completion
            self.log_event("task_completed", f"Generated response: {response.content[:100]}")
            self.update_task(task_id, "success")
            
            return response.content
        except Exception as e:
            self.log_event("task_failed", f"Error: {str(e)}")
            self.update_task(task_id, "failed")
            raise
```

## Monitoring & Alerts

### Dashboard Metrics
- **Active Agents**: Real-time count of active agents
- **Task Statistics**: Daily task counts and success rates
- **Cost Monitoring**: Daily cost tracking with threshold alerts
- **System Alerts**: Automatic alerts for failures and cost breaches

### Alert Types
- **Agent Failures**: Immediate alerts when tasks fail
- **Cost Thresholds**: Alerts when daily costs exceed limits
- **Agent Status**: Notifications when agents go offline

## Security Considerations

### API Key Management
- Use secure, randomly generated API keys
- Implement key rotation policies
- Store keys securely (environment variables)
- Use HTTPS in production

### Authentication
- API key-based authentication for agents
- Session authentication for web interface
- CSRF protection enabled
- Rate limiting recommended for production

## Production Deployment

### Environment Variables
```bash
SECRET_KEY=your-production-secret-key
DEBUG=False
ALLOWED_HOSTS=yourdomain.com
DATABASE_URL=postgresql://user:pass@localhost/overwatch
REDIS_URL=redis://localhost:6379/0
```

### Docker Setup
```dockerfile
FROM python:3.11
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "Home.wsgi:application"]
```

### Monitoring
- Use application monitoring (New Relic, DataDog)
- Set up log aggregation
- Monitor database performance
- Track API response times

## Development

### Adding New Event Types
1. Update `Event.EVENT_CHOICES` in `models.py`
2. Add corresponding serializer validation
3. Update frontend event handling

### Custom Metrics
1. Add new model fields for tracking
2. Update API serializers
3. Modify dashboard JavaScript
4. Add database migrations

### Extending API
1. Create new views in `api_views.py`
2. Add URL patterns in `api_urls.py`
3. Update serializers as needed
4. Add frontend integration

## Troubleshooting

### Common Issues
- **CORS Errors**: Add `cors-headers` to installed apps
- **API Authentication**: Check API key format and headers
- **Database Issues**: Run migrations and check SQLite file permissions
- **Static Files**: Ensure `STATICFILES_DIRS` is configured correctly

### Debug Mode
Enable debug mode for detailed error messages:
```python
DEBUG = True
```

### Logging
Add to settings.py for comprehensive logging:
```python
LOGGING = {
    'version': 1,
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': 'overwatch.log',
        },
    },
    'loggers': {
        'overwatch': {
            'handlers': ['file'],
            'level': 'INFO',
            'propagate': True,
        },
    },
}
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is licensed under the MIT License.

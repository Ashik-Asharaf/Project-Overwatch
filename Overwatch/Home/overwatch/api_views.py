from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Q, Count, Sum, Avg
from django.http import JsonResponse
from .models import Agent, Task, Event, DailyReport
from .serializers import (
    AgentSerializer, TaskSerializer, EventSerializer, DailyReportSerializer,
    AgentRegistrationSerializer, TaskUpdateSerializer, EventCreateSerializer
)
import hashlib


def generate_api_key():
    """Generate a unique API key for agent authentication"""
    return hashlib.sha256(f"{timezone.now().timestamp()}".encode()).hexdigest()[:64]


@api_view(['POST'])
@permission_classes([AllowAny])
def register_agent(request):
    """Register a new AI agent with the command center"""
    serializer = AgentRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        # Check if agent with this API key already exists
        api_key = serializer.validated_data['api_key']
        if Agent.objects.filter(api_key=api_key).exists():
            return Response(
                {'error': 'Agent with this API key already exists'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create new agent
        agent = Agent.objects.create(
            name=serializer.validated_data['name'],
            description=serializer.validated_data.get('description', ''),
            model_used=serializer.validated_data.get('model_used', ''),
            api_key=api_key
        )
        
        return Response({
            'agent_id': agent.id,
            'name': agent.name,
            'api_key': agent.api_key,
            'status': agent.status,
            'registered_at': agent.created_at
        }, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def authenticate_agent(request):
    """Authenticate an agent using API key"""
    api_key = request.data.get('api_key')
    if not api_key:
        return Response({'error': 'API key required'}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        agent = Agent.objects.get(api_key=api_key)
        return Response({
            'agent_id': agent.id,
            'name': agent.name,
            'status': agent.status
        })
    except Agent.DoesNotExist:
        return Response({'error': 'Invalid API key'}, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['POST'])
@permission_classes([AllowAny])
def create_task(request):
    """Create or update a task for an agent"""
    api_key = request.headers.get('X-API-Key') or request.data.get('api_key')
    if not api_key:
        return Response({'error': 'API key required'}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        agent = Agent.objects.get(api_key=api_key)
    except Agent.DoesNotExist:
        return Response({'error': 'Invalid API key'}, status=status.HTTP_401_UNAUTHORIZED)
    
    serializer = TaskUpdateSerializer(data=request.data)
    if serializer.is_valid():
        external_task_id = serializer.validated_data['external_task_id']
        
        task, created = Task.objects.update_or_create(
            agent=agent,
            external_task_id=external_task_id,
            defaults=serializer.validated_data
        )
        
        return Response({
            'task_id': task.id,
            'external_task_id': task.external_task_id,
            'status': task.status,
            'created': created
        })
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def log_event(request):
    """Log an event from an AI agent"""
    api_key = request.headers.get('X-API-Key') or request.data.get('api_key')
    if not api_key:
        return Response({'error': 'API key required'}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        agent = Agent.objects.get(api_key=api_key)
    except Agent.DoesNotExist:
        return Response({'error': 'Invalid API key'}, status=status.HTTP_401_UNAUTHORIZED)
    
    serializer = EventCreateSerializer(data=request.data)
    if serializer.is_valid():
        # Find associated task if external_task_id provided
        task = None
        external_task_id = serializer.validated_data.get('external_task_id')
        if external_task_id:
            try:
                task = Task.objects.get(agent=agent, external_task_id=external_task_id)
            except Task.DoesNotExist:
                pass
        
        event = Event.objects.create(
            agent=agent,
            task=task,
            event_type=serializer.validated_data['event_type'],
            summary=serializer.validated_data['summary'],
            tool_name=serializer.validated_data.get('tool_name', ''),
            cost_estimate=serializer.validated_data.get('cost_estimate')
        )
        
        return Response({
            'event_id': event.id,
            'timestamp': event.timestamp,
            'event_type': event.event_type
        }, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def get_agents(request):
    """Get all agents with their current status"""
    agents = Agent.objects.all()
    serializer = AgentSerializer(agents, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def get_agent_detail(request, agent_id):
    """Get detailed information about a specific agent"""
    try:
        agent = Agent.objects.get(id=agent_id)
        serializer = AgentSerializer(agent)
        
        # Get recent tasks
        recent_tasks = Task.objects.filter(agent=agent).order_by('-created_at')[:10]
        task_serializer = TaskSerializer(recent_tasks, many=True)
        
        # Get recent events
        recent_events = Event.objects.filter(agent=agent).order_by('-timestamp')[:20]
        event_serializer = EventSerializer(recent_events, many=True)
        
        return Response({
            'agent': serializer.data,
            'recent_tasks': task_serializer.data,
            'recent_events': event_serializer.data
        })
    except Agent.DoesNotExist:
        return Response({'error': 'Agent not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
def get_dashboard_stats(request):
    """Get dashboard statistics"""
    # Agent stats
    total_agents = Agent.objects.count()
    active_agents = Agent.objects.filter(status='active').count()
    
    # Task stats for today
    today = timezone.now().date()
    today_tasks = Task.objects.filter(created_at__date=today)
    total_tasks_today = today_tasks.count()
    success_tasks_today = today_tasks.filter(status='success').count()
    failed_tasks_today = today_tasks.filter(status='failed').count()
    
    # Cost stats
    total_cost_today = Event.objects.filter(
        timestamp__date=today,
        cost_estimate__isnull=False
    ).aggregate(total=Sum('cost_estimate'))['total'] or 0
    
    # Recent events for alerts
    recent_failures = Event.objects.filter(
        event_type='task_failed',
        timestamp__gte=timezone.now() - timezone.timedelta(hours=24)
    ).order_by('-timestamp')[:5]
    
    alerts = []
    for event in recent_failures:
        alerts.append({
            'type': 'failure',
            'message': f"Agent '{event.agent.name}' failed: {event.summary}",
            'timestamp': event.timestamp
        })
    
    # Cost threshold alerts (simplified)
    if total_cost_today and total_cost_today > 100:  # $100 daily threshold
        alerts.append({
            'type': 'cost',
            'message': f"Daily cost threshold exceeded: ${total_cost_today}",
            'timestamp': timezone.now()
        })
    
    return Response({
        'agents': {
            'total': total_agents,
            'active': active_agents
        },
        'tasks_today': {
            'total': total_tasks_today,
            'success': success_tasks_today,
            'failed': failed_tasks_today
        },
        'cost_today': float(total_cost_today),
        'alerts': alerts
    })


@api_view(['GET'])
def get_agent_timeline(request, agent_id=None):
    """Get timeline of events for all agents or specific agent"""
    if agent_id:
        try:
            agent = Agent.objects.get(id=agent_id)
            events = Event.objects.filter(agent=agent).order_by('-timestamp')[:50]
        except Agent.DoesNotExist:
            return Response({'error': 'Agent not found'}, status=status.HTTP_404_NOT_FOUND)
    else:
        events = Event.objects.all().order_by('-timestamp')[:100]
    
    serializer = EventSerializer(events, many=True)
    return Response(serializer.data)


@api_view(['POST'])
def update_agent_status(request, agent_id):
    """Update agent status (pause/resume)"""
    try:
        agent = Agent.objects.get(id=agent_id)
        new_status = request.data.get('status')
        
        if new_status not in ['active', 'paused']:
            return Response({'error': 'Invalid status'}, status=status.HTTP_400_BAD_REQUEST)
        
        agent.status = new_status
        agent.save()
        
        return Response({
            'agent_id': agent.id,
            'status': agent.status
        })
    except Agent.DoesNotExist:
        return Response({'error': 'Agent not found'}, status=status.HTTP_404_NOT_FOUND)

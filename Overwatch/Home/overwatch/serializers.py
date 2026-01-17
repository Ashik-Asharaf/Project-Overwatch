from rest_framework import serializers
from .models import Agent, Task, Event, DailyReport


class AgentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Agent
        fields = ['id', 'name', 'description', 'status', 'model_used', 'created_at']
        read_only_fields = ['id', 'created_at']


class TaskSerializer(serializers.ModelSerializer):
    agent_name = serializers.CharField(source='agent.name', read_only=True)
    
    class Meta:
        model = Task
        fields = ['id', 'agent', 'agent_name', 'external_task_id', 'status', 
                 'started_at', 'completed_at', 'created_at']
        read_only_fields = ['id', 'created_at']


class EventSerializer(serializers.ModelSerializer):
    agent_name = serializers.CharField(source='agent.name', read_only=True)
    task_external_id = serializers.CharField(source='task.external_task_id', read_only=True)
    
    class Meta:
        model = Event
        fields = ['id', 'agent', 'agent_name', 'task', 'task_external_id', 
                 'event_type', 'summary', 'tool_name', 'cost_estimate', 'timestamp', 'created_at']
        read_only_fields = ['id', 'created_at']


class DailyReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = DailyReport
        fields = ['id', 'date', 'total_tasks', 'success_count', 'failure_count', 
                 'total_cost', 'summary_text', 'created_at']
        read_only_fields = ['id', 'created_at']


class AgentRegistrationSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=200)
    description = serializers.CharField(required=False, allow_blank=True)
    model_used = serializers.CharField(max_length=200, required=False, allow_blank=True)
    api_key = serializers.CharField(max_length=128)
    platform = serializers.CharField(max_length=100)  # openai, claude, custom, etc.


class TaskUpdateSerializer(serializers.Serializer):
    external_task_id = serializers.CharField(max_length=200)
    status = serializers.ChoiceField(choices=Task.STATUS_CHOICES)
    started_at = serializers.DateTimeField(required=False, allow_null=True)
    completed_at = serializers.DateTimeField(required=False, allow_null=True)


class EventCreateSerializer(serializers.Serializer):
    external_task_id = serializers.CharField(max_length=200, required=False, allow_blank=True)
    event_type = serializers.ChoiceField(choices=Event.EVENT_CHOICES)
    summary = serializers.CharField(max_length=500)
    tool_name = serializers.CharField(max_length=200, required=False, allow_blank=True)
    cost_estimate = serializers.DecimalField(max_digits=12, decimal_places=4, required=False, allow_null=True)

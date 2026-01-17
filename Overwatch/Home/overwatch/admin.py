from django.contrib import admin
from . import models


@admin.register(models.Agent)
class AgentAdmin(admin.ModelAdmin):
	list_display = ('id', 'name', 'owner', 'status', 'model_used', 'created_at')
	search_fields = ('name', 'owner__username', 'model_used')


@admin.register(models.Task)
class TaskAdmin(admin.ModelAdmin):
	list_display = ('id', 'agent', 'external_task_id', 'status', 'started_at', 'completed_at')
	search_fields = ('external_task_id',)


@admin.register(models.Event)
class EventAdmin(admin.ModelAdmin):
	list_display = ('id', 'agent', 'task', 'event_type', 'timestamp', 'cost_estimate')
	list_filter = ('event_type', 'agent')
	search_fields = ('summary', 'tool_name')


@admin.register(models.DailyReport)
class DailyReportAdmin(admin.ModelAdmin):
	list_display = ('id', 'date', 'owner', 'total_tasks', 'total_cost', 'created_at')
	search_fields = ('owner__username',)

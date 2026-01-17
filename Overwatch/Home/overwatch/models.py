from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()


class Agent(models.Model):
	STATUS_ACTIVE = 'active'
	STATUS_PAUSED = 'paused'
	STATUS_CHOICES = [
		(STATUS_ACTIVE, 'Active'),
		(STATUS_PAUSED, 'Paused')
	]

	name = models.CharField(max_length=200)
	description = models.TextField(blank=True)
	owner = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='agents')
	status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_ACTIVE)
	model_used = models.CharField(max_length=200, blank=True)
	api_key = models.CharField(max_length=128, unique=True)
	created_at = models.DateTimeField(auto_now_add=True)

	def __str__(self):
		return f"{self.name} ({self.id})"


class Task(models.Model):
	STATUS_RUNNING = 'running'
	STATUS_SUCCESS = 'success'
	STATUS_FAILED = 'failed'
	STATUS_CHOICES = [
		(STATUS_RUNNING, 'Running'),
		(STATUS_SUCCESS, 'Success'),
		(STATUS_FAILED, 'Failed')
	]

	agent = models.ForeignKey(Agent, on_delete=models.CASCADE, related_name='tasks')
	external_task_id = models.CharField(max_length=200)
	status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_RUNNING)
	started_at = models.DateTimeField(null=True, blank=True)
	completed_at = models.DateTimeField(null=True, blank=True)
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		unique_together = ('agent', 'external_task_id')

	def __str__(self):
		return f"Task {self.external_task_id} [{self.status}]"


class Event(models.Model):
	TYPE_TASK_STARTED = 'task_started'
	TYPE_DECISION = 'decision'
	TYPE_TOOL_CALLED = 'tool_called'
	TYPE_TOOL_RESULT = 'tool_result'
	TYPE_TASK_COMPLETED = 'task_completed'
	TYPE_TASK_FAILED = 'task_failed'

	EVENT_CHOICES = [
		(TYPE_TASK_STARTED, 'Task Started'),
		(TYPE_DECISION, 'Decision'),
		(TYPE_TOOL_CALLED, 'Tool Called'),
		(TYPE_TOOL_RESULT, 'Tool Result'),
		(TYPE_TASK_COMPLETED, 'Task Completed'),
		(TYPE_TASK_FAILED, 'Task Failed'),
	]

	agent = models.ForeignKey(Agent, on_delete=models.CASCADE, related_name='events')
	task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='events', null=True, blank=True)
	event_type = models.CharField(max_length=30, choices=EVENT_CHOICES)
	summary = models.CharField(max_length=500)
	tool_name = models.CharField(max_length=200, blank=True, null=True)
	cost_estimate = models.DecimalField(max_digits=12, decimal_places=4, null=True, blank=True)
	timestamp = models.DateTimeField(default=timezone.now)

	created_at = models.DateTimeField(auto_now_add=True)

	def __str__(self):
		return f"{self.event_type} @ {self.timestamp}"


class DailyReport(models.Model):
	date = models.DateField()
	owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='daily_reports')
	total_tasks = models.IntegerField(default=0)
	success_count = models.IntegerField(default=0)
	failure_count = models.IntegerField(default=0)
	total_cost = models.DecimalField(max_digits=12, decimal_places=4, default=0)
	summary_text = models.TextField(blank=True)
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		unique_together = ('date', 'owner')

	def __str__(self):
		return f"DailyReport {self.owner} {self.date}"

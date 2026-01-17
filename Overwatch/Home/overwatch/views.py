from django.shortcuts import render
from django.db.models import Sum, Count, Avg, Q
from django.utils import timezone
from datetime import datetime, timedelta
from .models import Agent, Task, Event, DailyReport

# Create your views here.

def index(request):
    return render(request, 'index.html')


def agents(request):
    return render(request, 'agents.html')


def agent_timeline(request):
    return render(request, 'agent_timeline.html')


def dashboard(request):
    return render(request, 'dashboard.html')


def audit_logs(request):
    """View for comprehensive audit logs"""
    return render(request, 'audit_logs.html')


def cost_analytics(request):
    """View for cost analytics and reporting"""
    return render(request, 'cost_analytics.html')


def settings_page(request):
    """View for system settings and configuration"""
    return render(request, 'settings.html')
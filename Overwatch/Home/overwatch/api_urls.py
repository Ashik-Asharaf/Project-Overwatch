from django.urls import path
from . import api_views

urlpatterns = [
    # Agent management
    path('register/', api_views.register_agent, name='api_register_agent'),
    path('auth/', api_views.authenticate_agent, name='api_authenticate_agent'),
    path('agents/', api_views.get_agents, name='api_get_agents'),
    path('agents/<int:agent_id>/', api_views.get_agent_detail, name='api_get_agent_detail'),
    path('agents/<int:agent_id>/status/', api_views.update_agent_status, name='api_update_agent_status'),
    
    # Task management
    path('tasks/', api_views.create_task, name='api_create_task'),
    
    # Event logging
    path('events/', api_views.log_event, name='api_log_event'),
    
    # Dashboard and analytics
    path('dashboard/stats/', api_views.get_dashboard_stats, name='api_dashboard_stats'),
    path('timeline/', api_views.get_agent_timeline, name='api_timeline_all'),
    path('timeline/<int:agent_id>/', api_views.get_agent_timeline, name='api_timeline_agent'),
]

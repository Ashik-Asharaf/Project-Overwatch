from django.contrib import admin
from django.urls import path, include

from overwatch import views

urlpatterns = [
    path('', views.index, name='index'),
    path('agents/', views.agents, name='agents'),
    path('agents/timeline/', views.agent_timeline, name='agent_timeline'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('audit/', views.audit_logs, name='audit_logs'),
    path('analytics/', views.cost_analytics, name='cost_analytics'),
    path('settings/', views.settings_page, name='settings_page'),
    path('api/', include('overwatch.api_urls')),
]

from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('volunteer/', views.volunteer_panel, name='volunteer_panel'),
    path('analytics/', views.analytics, name='analytics'),

    # API
    path('api/alerts/', views.AlertListCreate.as_view(), name='api_alerts'),
    path('api/reports/', views.ReportCreate.as_view(), name='api_reports'),
    path('api/resources/', views.ResourceList.as_view(), name='api_resources'),
    path('api/volunteers/', views.VolunteerList.as_view(), name='api_volunteers'),
    path('api/missions/', views.MissionCreate.as_view(), name='api_missions'),
    path('api/accept_mission/', views.accept_mission, name='api_accept_mission'),
    path('api/verify_report/', views.verify_report, name='api_verify_report'),
    path('api/create_mission/', views.create_mission_for_report, name='api_create_mission'),
    path('api/score_text/', views.score_text, name='api_score_text'),
    path('api/analytics/alerts_by_day/', views.alerts_by_day, name='api_alerts_by_day'),
    path('api/analytics/alerts_by_level/', views.alerts_by_level, name='api_alerts_by_level'),
    path('api/analytics/reports_by_day/', views.reports_by_day, name='api_reports_by_day'),
    path('api/analytics/resources_by_type/', views.resources_by_type, name='api_resources_by_type'),
]

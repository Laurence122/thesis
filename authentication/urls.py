from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('upload-material/', views.upload_reading_material, name='upload_material'),
    path('materials/', views.list_reading_materials, name='list_materials'),
    path('courses/', views.list_courses, name='list_courses'),
    path('tts/<int:material_id>/', views.tts_playback, name='tts_playback'),
    path('record/<int:material_id>/', views.record_reading_attempt, name='record_attempt'),
    path('report/', views.generate_report, name='generate_report'),
    path('manage-users/', views.manage_users, name='manage_users'),
    path('system-settings/', views.system_settings, name='system_settings'),
]

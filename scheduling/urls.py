from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'scheduling'

urlpatterns = [
    # Public and Teacher views
    path('', views.timetable_view, name='timetable'),
    path('login/', auth_views.LoginView.as_view(template_name='scheduling/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='scheduling:timetable'), name='logout'),
    path('preferences/', views.desiderata_view, name='desiderata'),

    # Admin tools
    path('schedule/create/', views.schedule_creation_view, name='schedule_create'),
    path('api/get-available-rooms/', views.get_available_rooms, name='api_get_available_rooms'),
]

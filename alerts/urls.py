from django.urls import path
from . import views

app_name = 'alerts'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('ndma/', views.ndma_dashboard, name='ndma_dashboard'),
]

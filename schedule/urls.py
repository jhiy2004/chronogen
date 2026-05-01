from django.urls import path

from . import views

app_name = 'schedule'
urlpatterns = [
    path('', views.create_schedule, name='create_schedule'),
    path('<int:schedule_id>/', views.detail_schedule, name='detail_schedule'),
    path('save/', views.save_schedule, name='save_schedule'),
]

from django.urls import path, include

from . import views

app_name = 'planning'
urlpatterns = [
    path('', views.list_plannings, name='list_plannings'),
    path('create/', views.create_planning, name='create_planning'),
    path('<int:id>/', views.detail_planning, name='detail_planning'),
    path('<int:planning_id>/task/', views.create_task, name='create_task'),
    path('<int:planning_id>/free/', views.create_freetime, name='create_freetime'),
    path('<int:planning_id>/task/edit/<int:id>/', views.edit_task, name='edit_task'),
    path('<int:planning_id>/task/delete/<int:id>/', views.delete_task, name='delete_task'),
    path('<int:planning_id>/free/edit/<int:id>/', views.edit_freetime, name='edit_freetime'),
    path('<int:planning_id>/free/delete/<int:id>/', views.delete_freetime, name='delete_freetime'),
    path('<int:planning_id>/schedule/', include('schedule.urls'))
]

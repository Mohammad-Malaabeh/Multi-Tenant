from django.urls import path
from . import views

app_name = 'tasks'

urlpatterns = [
                                                                                    
    path('', views.TaskListView.as_view(), name='list'),

                                                 
    path('project/<uuid:project_pk>/create/', views.TaskCreateView.as_view(), name='create_in_project'),
    path('project/<uuid:project_pk>/<uuid:pk>/', views.TaskDetailView.as_view(), name='detail'),
    path('project/<uuid:project_pk>/<uuid:pk>/update/', views.TaskUpdateView.as_view(), name='update'),
    path('project/<uuid:project_pk>/<uuid:pk>/delete/', views.TaskDeleteView.as_view(), name='delete'),

                                           
    path('project/<uuid:project_pk>/<uuid:pk>/comment/', views.add_comment_to_task, name='add_comment'),
]
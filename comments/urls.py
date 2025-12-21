from django.urls import path
from . import views

app_name = 'comments'

urlpatterns = [
                                                                                                            
                                                                           
                                                                                  
    path('<uuid:pk>/delete/', views.CommentDeleteView.as_view(), name='delete'),
]
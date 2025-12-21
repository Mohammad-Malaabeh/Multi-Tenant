from django.urls import re_path

from . import consumers

websocket_urlpatterns = [
                                    
    re_path(r'ws/(?P<org_slug>[\w-]+)/tasks/$', consumers.TaskConsumer.as_asgi()),
    
                                   
    re_path(r'ws/(?P<org_slug>[\w-]+)/projects/(?P<project_pk>[\w-]+)/tasks/$', consumers.ProjectTaskConsumer.as_asgi()),
    
                                       
    re_path(r'ws/(?P<org_slug>[\w-]+)/projects/$', consumers.ProjectConsumer.as_asgi()),
    
                               
    re_path(r'ws/(?P<org_slug>[\w-]+)/tasks/(?P<task_pk>[\w-]+)/comments/$', consumers.CommentConsumer.as_asgi()),
    
                                 
    re_path(r'ws/(?P<org_slug>[\w-]+)/presence/$', consumers.PresenceConsumer.as_asgi()),
]

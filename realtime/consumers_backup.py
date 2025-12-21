import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.utils import timezone
from organizations.models import OrganizationMembership
from projects.models import Project
from tasks.models import Task
from comments.models import Comment

class TaskConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.organization_slug = self.scope['url_route']['kwargs']['org_slug']
        self.organization_group_name = f'org_{self.organization_slug}_tasks'

        user = self.scope['user']
        if not user.is_authenticated:
            await self.close()
            return

                                                       
        is_member = await database_sync_to_async(
            lambda: OrganizationMembership.objects.filter(
                organization__slug=self.organization_slug,
                user=user
            ).exists()
        )()

        if not is_member:
            await self.close()
            return

        await self.channel_layer.group_add(
            self.organization_group_name,
            self.channel_name
        )
        await self.accept()
        print(f"WebSocket connected for organization: {self.organization_slug} by user: {user.email}")


    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.organization_group_name,
            self.channel_name
        )
        print(f"WebSocket disconnected for organization: {self.organization_slug}")

    async def receive(self, text_data):
                                                                                        
                                                                 
        pass

                                                   
    async def task_update(self, event):
        await self.send(text_data=json.dumps({
            'type': 'task_update',
            'data': event['data']
        }))

    async def comment_add(self, event):
        await self.send(text_data=json.dumps({
            'type': 'comment_add',
            'data': event['data']
        }))

    async def project_update(self, event):
        await self.send(text_data=json.dumps({
            'type': 'project_update',
            'data': event['data']
        }))


class ProjectTaskConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.organization_slug = self.scope['url_route']['kwargs']['org_slug']
        self.project_pk = self.scope['url_route']['kwargs']['project_pk']
        self.project_group_name = f'org_{self.organization_slug}_project_{self.project_pk}_tasks'

        user = self.scope['user']
        if not user.is_authenticated:
            await self.close()
            return

                                                                                     
        is_member_of_project_org = await database_sync_to_async(
            lambda: Project.objects.filter(
                organization__slug=self.organization_slug,
                id=self.project_pk,
                organization__organizationmembership__user=user
            ).exists()
        )()

        if not is_member_of_project_org:
            await self.close()
            return

        await self.channel_layer.group_add(
            self.project_group_name,
            self.channel_name
        )
        await self.accept()
        print(f"WebSocket connected for project: {self.project_pk} in org: {self.organization_slug} by user: {user.email}")

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.project_group_name,
            self.channel_name
        )
        print(f"WebSocket disconnected for project: {self.project_pk}")

    async def receive(self, text_data):
                                                                          
        pass

    async def task_update(self, event):
        await self.send(text_data=json.dumps({
            'type': 'task_update',
            'data': event['data']
        }))

    async def comment_add(self, event):
        await self.send(text_data=json.dumps({
            'type': 'comment_add',
            'data': event['data']
        }))
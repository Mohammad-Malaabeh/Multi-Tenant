import json
import uuid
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

        user = self.scope.get('user')
        if not user or not getattr(user, 'is_authenticated', False):
            await self.close()
            return

        self.user = user

                                                       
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

    async def receive(self, text_data=None, bytes_data=None):
        if text_data is None:
            return

        try:
            data = json.loads(text_data)
        except json.JSONDecodeError:
            return

        message_type = data.get('type')
        
        if message_type == 'typing':
            await self.channel_layer.group_send(
                self.organization_group_name,
                {
                    'type': 'typing_indicator',
                    'data': {
                        'user': self.user.email,
                        'is_typing': data.get('is_typing', False),
                        'task_id': data.get('task_id')
                    }
                }
            )

                                                   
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

    async def typing_indicator(self, event):
        await self.send(text_data=json.dumps({
            'type': 'typing_indicator',
            'data': event['data']
        }))


class ProjectTaskConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.organization_slug = self.scope['url_route']['kwargs']['org_slug']
        self.project_pk = self.scope['url_route']['kwargs']['project_pk']
        self.project_group_name = f'org_{self.organization_slug}_project_{self.project_pk}_tasks'

        user = self.scope.get('user')
        if not user or not getattr(user, 'is_authenticated', False):
            await self.close()
            return

        self.user = user

        try:
            project_id = uuid.UUID(str(self.project_pk))
        except (TypeError, ValueError):
            await self.close()
            return

                                                                                     
        is_member_of_project_org = await database_sync_to_async(
            lambda: Project.objects.filter(
                organization__slug=self.organization_slug,
                id=project_id,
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

    async def receive(self, text_data=None, bytes_data=None):
        if text_data is None:
            return

        try:
            data = json.loads(text_data)
        except json.JSONDecodeError:
            return

        message_type = data.get('type')
        
        if message_type == 'task_status_change':
                                                              
            await self.channel_layer.group_send(
                self.project_group_name,
                {
                    'type': 'task_status_update',
                    'data': {
                        'task_id': data.get('task_id'),
                        'new_status': data.get('new_status'),
                        'updated_by': self.user.email
                    }
                }
            )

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

    async def task_status_update(self, event):
        await self.send(text_data=json.dumps({
            'type': 'task_status_update',
            'data': event['data']
        }))


class ProjectConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.organization_slug = self.scope['url_route']['kwargs']['org_slug']
        self.organization_group_name = f'org_{self.organization_slug}_projects'

        user = self.scope.get('user')
        if not user or not getattr(user, 'is_authenticated', False):
            await self.close()
            return

        self.user = user

                                                       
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
        print(f"WebSocket connected for projects in organization: {self.organization_slug} by user: {user.email}")

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.organization_group_name,
            self.channel_name
        )
        print(f"WebSocket disconnected for projects in organization: {self.organization_slug}")

    async def receive(self, text_data=None, bytes_data=None):
        if text_data is None:
            return

        try:
            data = json.loads(text_data)
        except json.JSONDecodeError:
            return

                                        
        message_type = data.get('type')
        
        if message_type == 'typing_indicator':
                                                       
            await self.channel_layer.group_send(
                self.organization_group_name,
                {
                    'type': 'typing_indicator',
                    'data': {
                        'user': self.user.email,
                        'is_typing': data.get('is_typing', False),
                        'project_id': data.get('project_id')
                    }
                }
            )

    async def project_update(self, event):
        await self.send(text_data=json.dumps({
            'type': 'project_update',
            'data': event['data']
        }))

    async def typing_indicator(self, event):
        await self.send(text_data=json.dumps({
            'type': 'typing_indicator',
            'data': event['data']
        }))


class CommentConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.organization_slug = self.scope['url_route']['kwargs']['org_slug']
        self.task_pk = self.scope['url_route']['kwargs']['task_pk']
        self.task_group_name = f'org_{self.organization_slug}_task_{self.task_pk}_comments'

        user = self.scope.get('user')
        if not user or not getattr(user, 'is_authenticated', False):
            await self.close()
            return

        self.user = user

        try:
            task_id = uuid.UUID(str(self.task_pk))
        except (TypeError, ValueError):
            await self.close()
            return

                                                                                  
        has_access = await database_sync_to_async(
            lambda: Task.objects.filter(
                organization__slug=self.organization_slug,
                id=task_id,
                organization__organizationmembership__user=user
            ).exists()
        )()

        if not has_access:
            await self.close()
            return

        await self.channel_layer.group_add(
            self.task_group_name,
            self.channel_name
        )
        await self.accept()
        print(f"WebSocket connected for comments on task: {self.task_pk} in org: {self.organization_slug} by user: {user.email}")

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.task_group_name,
            self.channel_name
        )
        print(f"WebSocket disconnected for comments on task: {self.task_pk}")

    async def comment_add(self, event):
        await self.send(text_data=json.dumps({
            'type': 'comment_add',
            'data': event['data']
        }))

    async def comment_update(self, event):
        await self.send(text_data=json.dumps({
            'type': 'comment_update',
            'data': event['data']
        }))

    async def comment_delete(self, event):
        await self.send(text_data=json.dumps({
            'type': 'comment_delete',
            'data': event['data']
        }))


class PresenceConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.organization_slug = self.scope['url_route']['kwargs']['org_slug']
        self.presence_group_name = f'org_{self.organization_slug}_presence'

        user = self.scope.get('user')
        if not user or not getattr(user, 'is_authenticated', False):
            await self.close()
            return

        self.user = user

                                                       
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
            self.presence_group_name,
            self.channel_name
        )
        await self.accept()

                                                
        await self.channel_layer.group_send(
            self.presence_group_name,
            {
                'type': 'user_online',
                'data': {
                    'user_id': str(user.id),
                    'user_email': user.email,
                    'user_name': f"{user.first_name} {user.last_name}".strip(),
                    'timestamp': str(timezone.now())
                }
            }
        )
        print(f"WebSocket connected for presence in organization: {self.organization_slug} by user: {user.email}")

    async def disconnect(self, close_code):
        user = self.scope.get('user')
        if not user:
            return
        await self.channel_layer.group_discard(
            self.presence_group_name,
            self.channel_name
        )

                                                 
        await self.channel_layer.group_send(
            self.presence_group_name,
            {
                'type': 'user_offline',
                'data': {
                    'user_id': str(user.id),
                    'user_email': user.email,
                    'user_name': f"{user.first_name} {user.last_name}".strip(),
                    'timestamp': str(timezone.now())
                }
            }
        )
        print(f"WebSocket disconnected for presence in organization: {self.organization_slug}")

    async def user_online(self, event):
        await self.send(text_data=json.dumps({
            'type': 'user_online',
            'data': event['data']
        }))

    async def user_offline(self, event):
        await self.send(text_data=json.dumps({
            'type': 'user_offline',
            'data': event['data']
        }))

    async def user_typing(self, event):
        await self.send(text_data=json.dumps({
            'type': 'user_typing',
            'data': event['data']
        }))


                                                     
class NotificationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.organization_slug = self.scope['url_route']['kwargs']['org_slug']
        self.user = self.scope.get('user')
        
        if not self.user or not getattr(self.user, 'is_authenticated', False):
            await self.close()
            return

                                                       
        is_member = await database_sync_to_async(
            lambda: OrganizationMembership.objects.filter(
                organization__slug=self.organization_slug,
                user=self.user
            ).exists()
        )()

        if not is_member:
            await self.close()
            return

                                                 
        self.user_channel_name = f'user_{self.user.id}_notifications'
        
        await self.channel_layer.group_add(
            self.user_channel_name,
            self.channel_name
        )
        await self.accept()
        print(f"WebSocket connected for notifications for user: {self.user.email}")

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.user_channel_name,
            self.channel_name
        )
        print(f"WebSocket disconnected for notifications for user: {self.user.email}")

    async def notification_send(self, event):
        await self.send(text_data=json.dumps({
            'type': 'notification',
            'data': event['data']
        }))

    async def system_announcement(self, event):
        await self.send(text_data=json.dumps({
            'type': 'system_announcement',
            'data': event['data']
        }))

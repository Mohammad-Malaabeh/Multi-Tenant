import factory
from .models import Comment
from tasks.factories import TaskFactory
from accounts.factories import UserFactory

class CommentFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Comment

    content = factory.Faker('paragraph')
    task = factory.SubFactory(TaskFactory)
    organization = factory.SelfAttribute('task.organization')
    author = factory.SubFactory(UserFactory)

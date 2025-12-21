import factory
from .models import Task
from projects.factories import ProjectFactory
from organizations.factories import OrganizationFactory
from accounts.factories import UserFactory

class TaskFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Task

    title = factory.Sequence(lambda n: f"Task {n}")
    description = factory.Faker('sentence')
    project = factory.SubFactory(ProjectFactory)
    organization = factory.SelfAttribute('project.organization')
    created_by = factory.SubFactory(UserFactory)
    status = 'Open'
    priority = 'Medium'

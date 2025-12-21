# Multi-Tenant SaaS Platform

A production-ready, enterprise-grade multi-tenant SaaS application built with Django and Angular. Users can manage projects, tasks, comments, and files within isolated organizations.

## App Overview

This platform helps businesses manage their internal operations:

- **Users** collaborate on projects, track tasks, and share files in real-time
- **Managers** oversee organization members and project progress
- **Admins** manage subscriptions, billing, and system-wide settings
- Real-time updates via WebSockets (Django Channels) and email notifications (Celery)

## Why I built it

A comprehensive, production-ready Django app to practice:

- **Multi-Tenancy**: Request-based tenant isolation using subdomains and headers
- **Role-Based Access Control (RBAC)**: Fine-grained permissions with Django groups
- **Real-Time Features**: WebSockets for live collaboration using Django Channels
- **Background Processing**: Asynchronous tasks with Celery and Redis
- **Docker Containerization**: Full-stack containerized environment

### Getting Started

## Local Setup

```bash
# clone
git clone <repo-url>
cd multi-tenant

# install Python dependencies
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt

# install JS dependencies
cd multi-tenant-frontend
npm install
cd ..

# env
cp .env.example .env
# then edit .env and set DB/REDIS/STRIPE configs

# database
python manage.py migrate

# build frontend
cd multi-tenant-frontend
npm run build
cd ..

# run Redis (dev)
# docker run -d -p 6379:6379 redis:alpine

# run server (dev)
python manage.py runserver
# App will be available at http://localhost:8000

# in another terminal, start queue worker
celery -A config worker -l info

# (optional) for development with hot reload
cd multi-tenant-frontend
ng serve
```

## Docker Setup

```bash
# Start all services
docker-compose up -d

# Initial setup (run these after first start)
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser
docker-compose exec web python manage.py loaddata demo_data

# Access application
# Frontend: http://localhost:4200
# Backend API: http://localhost:8000/api/

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## Environment Variables (.env)

```env
# Django Settings
SECRET_KEY=dev-secret-key-change-in-prod
DEBUG=True
ALLOWED_HOSTS=*

# Database (PostgreSQL)
postgres://postgres:postgres@postgres:5432/multitenant_db

# Redis
REDIS_URL=redis://redis:6379/1
CELERY_BROKER_URL=redis://redis:6379/0

# Email
EMAIL_HOST=mailhog
EMAIL_PORT=1025

# Stripe
STRIPE_PUBLIC_KEY=pk_test_your_public_key
STRIPE_SECRET_KEY=sk_test_your_secret_key
```

## Features

### Authentication & Roles

- Email login with JWT (SimpleJWT)
- Roles: Organization Owner, Admin, Member
- Organization-based permissions
- User profile management

### Project Management

- Full CRUD for Projects and Tasks
- Task assignment and detailed descriptions
- Priority and Status tracking
- Due date management

### Collaboration

- Real-time comments on tasks
- File attachments (AWS S3 compatible)
- Mentions and Notifications
- Activity streams

### Multi-Tenancy

- Organization-scoped data isolation
- Custom subdomains (org.domain.com)
- Header-based tenant selection (X-Organization-Slug)
- Member invitation flows

### Billing & Subscriptions

- Stripe integration
- Subscription plans and management
- Usage limits enforcement
- Invoice history

### Reporting & Analytics

- Task completion metrics
- Project progress tracking
- User activity logs

### Admin Features

- Organization lifecycle management
- User moderation
- System health monitoring

### API

- RESTful API with Django REST Framework
- OpenAPI/Swagger Documentation
- Rate limiting
- JWT Authentication

### Real-time Features

- Live task updates
- Typing indicators
- Online user status

### UI/UX

- Responsive design with Angular Material
- Modern, clean interface
- Drag-and-drop task management
- Dark mode support

## Technologies Used

- **Backend:** Python 3.11+, Django 5.2
- **Authentication:** Django REST Framework SimpleJWT
- **Database:** PostgreSQL 15+
- **Cache/Queue:** Redis 7+
- **Real-time:** Django Channels, Daphne
- **Task Queue:** Celery
- **Frontend:** Angular 18+, TypeScript
- **Styling:** Bootstrap 5, Angular Material
- **DevOps:** Docker, Docker Compose, Nginx
- **Payment:** Stripe
- **Testing:** Pytest, Cypress

## Attributions

- [Django Framework](https://www.djangoproject.com/)
- [Angular](https://angular.io/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [Django Channels](https://channels.readthedocs.io/)
- [Celery](https://docs.celeryq.dev/)

## Lessons Learned

- **Multi-Tenancy Architecture:** Implementing robust tenant isolation at the middleware and database level.
- **Real-Time Systems:** managing WebSocket connections and event broadcasting at scale.
- **State Management:** syncronizing frontend state with real-time backend updates.
- **Docker Orchestration:** Configuring complex multi-service environments for development and production.

## Next Steps

- [ ] Add mobile application
- [ ] Implement team chat
- [ ] Add calendar view for tasks
- [ ] Advanced reporting dashboard
- [ ] Single Sign-On (SSO) integration

## Author

**Name:** Mohammad Malabeh  
**GitHub:** [Mohammad-Malaabeh](https://github.com/Mohammad-Malaabeh)  
**Contact:** malaabehmohamed@gmail.com

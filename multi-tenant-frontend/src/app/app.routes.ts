import { Routes } from '@angular/router';
import { Login } from './accounts/login/login';
import { Signup } from './accounts/signup/signup';
import { Profile } from './accounts/profile/profile';
import { OrganizationList } from './organizations/organization-list/organization-list';
import { OrganizationDetail } from './organizations/organization-detail/organization-detail';
import { ProjectList } from './projects/project-list/project-list';
import { ProjectCreate } from './projects/project-create/project-create';
import { ProjectDetail } from './projects/project-detail/project-detail';
import { ProjectEdit } from './projects/project-edit/project-edit';
import { TaskList } from './tasks/task-list/task-list';
import { TaskCreate } from './tasks/task-create/task-create';
import { TaskDetail } from './tasks/task-detail/task-detail';
import { TaskEdit } from './tasks/task-edit/task-edit';
import { BillingDashboard } from './billing/billing-dashboard/billing-dashboard';
import { BillingPlan } from './billing/billing-plan/billing-plan';
import { BillingAnalytics } from './billing/billing-analytics/billing-analytics';
import { PaymentComponent } from './billing/payment/payment.component';
import { NotificationsPageComponent } from './notifications/notifications-page.component';
import { authGuard } from './core/guards/auth.guard';

export const routes: Routes = [
    { path: '', redirectTo: '/organizations', pathMatch: 'full' },
    { path: 'admin', redirectTo: '/organizations', pathMatch: 'full' }, // Redirect admin to organizations for now
    { path: 'accounts/login', component: Login },
    { path: 'accounts/signup', component: Signup },
    { path: 'accounts/profile', component: Profile, canActivate: [authGuard] },
    { path: 'organizations', component: OrganizationList, canActivate: [authGuard] },
    { path: 'organizations/:slug', component: OrganizationDetail, canActivate: [authGuard] },
    { path: 'projects', component: ProjectList, canActivate: [authGuard] },
    { path: 'projects/create', component: ProjectCreate, canActivate: [authGuard] },
    { path: 'projects/:id', component: ProjectDetail, canActivate: [authGuard] },
    { path: 'projects/:id/edit', component: ProjectEdit, canActivate: [authGuard] },
    { path: 'tasks', component: TaskList, canActivate: [authGuard] },
    { path: 'tasks/create', component: TaskCreate, canActivate: [authGuard] },
    { path: 'tasks/:id', component: TaskDetail, canActivate: [authGuard] },
    { path: 'tasks/:id/edit', component: TaskEdit, canActivate: [authGuard] },
    { path: 'notifications', component: NotificationsPageComponent, canActivate: [authGuard] },
    { path: 'billing', component: BillingDashboard, canActivate: [authGuard] },
    { path: 'billing/plan', component: BillingPlan, canActivate: [authGuard] },
    { path: 'billing/payment/:planId', component: PaymentComponent, canActivate: [authGuard] },
    { path: 'billing/analytics', component: BillingAnalytics, canActivate: [authGuard] },
];

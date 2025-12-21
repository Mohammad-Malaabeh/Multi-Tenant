import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, RouterModule } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { OrganizationService } from '../../services/organization';
import { ProjectService, Project } from '../../services/project';
import { TaskService, Task } from '../../services/task';
import { AuthService } from '../../services/auth';

@Component({
    selector: 'app-organization-detail',
    standalone: true,
    imports: [CommonModule, RouterModule, FormsModule],
    templateUrl: './organization-detail.html',
    styleUrl: './organization-detail.scss'
})
export class OrganizationDetail implements OnInit {
    organization: any = null;
    slug: string | null = null;
    isLoading = true;
    projects: Project[] = [];
    tasks: Task[] = [];
    members: any[] = [];
    newMemberEmail: string = '';
    newMemberRole: string = 'MEMBER';
    addMemberError: string = '';
    addMemberSuccess: string = '';
    memberActionError: string = '';
    memberActionSuccess: string = '';
    currentUserRole: string = '';
    availableRoles = ['MEMBER', 'ADMIN'];
    showDeleteModal: boolean = false;
    memberToDelete: any = null;
    currentUserEmail: string = '';

    constructor(
        private route: ActivatedRoute,
        private organizationService: OrganizationService,
        private projectService: ProjectService,
        private taskService: TaskService,
        private authService: AuthService
    ) { }

    ngOnInit() {
        this.route.paramMap.subscribe(params => {
            this.slug = params.get('slug');
            if (this.slug) {
                this.loadOrganization(this.slug);
            }
        });
    }

    loadOrganization(slug: string) {
        this.isLoading = true;
        this.organizationService.getOrganizations().subscribe(orgs => {
            this.organization = orgs.find(o => o.slug === slug);
            this.organizationService.setCurrentOrganization(this.organization || null);

            if (this.organization) {
                this.loadDashboardData();
            } else {
                this.isLoading = false;
            }
        });
    }

    loadDashboardData() {
        // The interceptor will attach the X-Organization-Slug header automatically
        // based on the current organization set in the service.
        this.projectService.getProjects().subscribe(projects => {
            this.projects = projects;
        });

        this.taskService.getTasks().subscribe(tasks => {
            this.tasks = tasks;
            this.isLoading = false;
        });

        // Load members
        if (this.organization) {
            this.loadMembers();
        }
    }

    loadMembers() {
        if (this.organization) {
            this.organizationService.getMembers(this.organization.id).subscribe({
                next: (members) => {
                    this.members = members;
                    // Set current user's role
                    const currentUserMember = members.find(m => m.user.email === this.getCurrentUserEmail());
                    this.currentUserRole = currentUserMember?.role || '';
                },
                error: (err) => {
                    console.error('Error loading members:', err);
                }
            });
        }
    }

    addMember() {
        this.addMemberError = '';
        this.addMemberSuccess = '';

        if (!this.newMemberEmail) {
            this.addMemberError = 'Please enter an email address';
            return;
        }

        if (this.organization) {
            this.organizationService.addMember(
                this.organization.id,
                this.newMemberEmail,
                this.newMemberRole
            ).subscribe({
                next: (response) => {
                    this.addMemberSuccess = response.detail || 'Member added successfully!';
                    this.newMemberEmail = '';
                    this.newMemberRole = 'MEMBER';
                    this.loadMembers(); // Reload members list
                },
                error: (err) => {
                    this.addMemberError = err.error?.detail || err.error?.email?.[0] || 'Failed to add member';
                }
            });
        }
    }

    removeMember(member: any) {
        this.memberToDelete = member;
        this.showDeleteModal = true;
    }

    confirmRemoveMember() {
        this.memberActionError = '';
        this.memberActionSuccess = '';

        if (this.organization && this.memberToDelete) {
            this.organizationService.removeMember(this.organization.id, this.memberToDelete.user.id).subscribe({
                next: (response) => {
                    this.memberActionSuccess = response.detail || 'Member removed successfully!';
                    this.showDeleteModal = false;
                    this.memberToDelete = null;
                    this.loadMembers(); // Reload members list
                },
                error: (err) => {
                    this.memberActionError = err.error?.detail || 'Failed to remove member';
                }
            });
        }
    }

    cancelRemoveMember() {
        this.showDeleteModal = false;
        this.memberToDelete = null;
    }

    editMemberRole(member: any, newRole: string) {
        this.memberActionError = '';
        this.memberActionSuccess = '';

        if (this.organization) {
            this.organizationService.editMemberRole(this.organization.id, member.user.id, newRole).subscribe({
                next: (response) => {
                    this.memberActionSuccess = response.detail || 'Member role updated successfully!';
                    this.loadMembers(); // Reload members list
                    // Stay on same page - no redirect needed
                },
                error: (err) => {
                    this.memberActionError = err.error?.detail || 'Failed to update member role';
                }
            });
        }
    }

    canManageMembers(): boolean {
        return this.currentUserRole === 'OWNER' || this.currentUserRole === 'ADMIN';
    }

    canEditRoles(): boolean {
        return this.currentUserRole === 'OWNER';
    }

    getCurrentUserEmail(): string {
        // Store current user locally to avoid subscription issues
        if (!this.currentUserEmail) {
            this.authService.currentUser$.subscribe(user => {
                this.currentUserEmail = user?.email || '';
            }).unsubscribe();
        }
        return this.currentUserEmail || '';
    }

    get projectsWithTasks() {
        return this.projects.map(project => ({
            ...project,
            tasks: this.tasks.filter(task => task.project === project.id)
        }));
    }
}

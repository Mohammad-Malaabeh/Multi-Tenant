import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Router } from '@angular/router';
import { ProjectService } from '../../services/project';
import { OrganizationService } from '../../services/organization';
import { AuthService } from '../../services/auth';
import { MatDialog } from '@angular/material/dialog';
import { MatButtonModule } from '@angular/material/button';
import { MatDialogModule } from '@angular/material/dialog';
import { ConfirmDialogComponent } from '../../shared/confirm-dialog/confirm-dialog.component';

@Component({
    selector: 'app-project-list',
    standalone: true,
    imports: [CommonModule, RouterModule, MatButtonModule, MatDialogModule],
    templateUrl: './project-list.html',
    styleUrl: './project-list.scss'
})
export class ProjectList implements OnInit {
    projects: any[] = [];
    isLoading = true;
    errorMessage = '';

    constructor(
        private projectService: ProjectService,
        private organizationService: OrganizationService,
        private authService: AuthService,
        private router: Router,
        private dialog: MatDialog
    ) { }

    ngOnInit() {
        if (!this.authService.isAuthenticated()) {
            console.log('ProjectList: Not authenticated, redirecting to login...');
            this.router.navigate(['/accounts/login']);
            return;
        }

        const token = localStorage.getItem('access_token');
        console.log('ProjectList: Checking token:', token ? 'Token exists' : 'No token');

        const org = this.organizationService.getCurrentOrganizationValue();
        console.log('ProjectList: Checking org:', org);

        if (!org) {
            console.log('ProjectList: No organization selected, redirecting...');
            this.router.navigate(['/organizations']);
            return;
        }
        this.loadProjects();
    }

    loadProjects() {
        this.isLoading = true;
        this.errorMessage = '';

        this.projectService.getProjects().subscribe({
            next: (projects) => {
                this.projects = projects;
                this.isLoading = false;
            },
            error: (err) => {
                console.error('Error loading projects:', err);
                this.errorMessage = 'Failed to load projects.';
                this.isLoading = false;
            }
        });
    }

    deleteProject(project: any) {
        const dialogRef = this.dialog.open(ConfirmDialogComponent, {
            data: {
                title: 'Delete Project',
                message: `Are you sure you want to delete "${project.name}"?`,
                confirmText: 'Delete',
                cancelText: 'Cancel',
                confirmColor: 'danger',
                cancelColor: 'default'
            }
        });

        dialogRef.afterClosed().subscribe(result => {
            if (result) {
                this.projectService.deleteProject(project.id).subscribe({
                    next: () => {
                        console.log('Project deleted successfully');
                        this.loadProjects(); // Reload list
                    },
                    error: (err) => {
                        console.error('Error deleting project:', err);
                        this.errorMessage = 'Failed to delete project.';
                    }
                });
            }
        });
    }
}

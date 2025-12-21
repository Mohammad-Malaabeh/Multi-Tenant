import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule, FormBuilder, FormGroup, Validators } from '@angular/forms';
import { Router, RouterModule, ActivatedRoute } from '@angular/router';
import { TaskService } from '../../services/task';
import { ProjectService } from '../../services/project';
import { OrganizationService } from '../../services/organization';
import { AuthService } from '../../services/auth';

@Component({
    selector: 'app-task-create',
    standalone: true,
    imports: [CommonModule, ReactiveFormsModule, RouterModule],
    templateUrl: './task-create.html',
    styleUrl: './task-create.scss'
})
export class TaskCreate implements OnInit {
    taskForm: FormGroup;
    projects: any[] = [];
    organizationMembers: any[] = [];
    isSubmitting = false;
    errorMessage = '';

    constructor(
        private fb: FormBuilder,
        private taskService: TaskService,
        private projectService: ProjectService,
        private organizationService: OrganizationService,
        private authService: AuthService,
        private router: Router,
        private route: ActivatedRoute
    ) {
        this.taskForm = this.fb.group({
            title: ['', Validators.required],
            description: [''],
            project: ['', Validators.required],
            assigned_to_id: [''],  // Add assigned_to field
            status: ['Open'],
            priority: ['Medium']
        });
    }

    ngOnInit() {
        if (!this.authService.isAuthenticated()) {
            this.router.navigate(['/accounts/login']);
            return;
        }

        const org = this.organizationService.getCurrentOrganizationValue();
        if (!org) {
            this.router.navigate(['/organizations']);
            return;
        }

        this.loadProjects();
        this.loadOrganizationMembers();

        // Check for project query parameter
        this.route.queryParams.subscribe(params => {
            if (params['project']) {
                this.taskForm.patchValue({ project: params['project'] });
            }
        });
    }

    loadProjects() {
        this.projectService.getProjects().subscribe({
            next: (projects) => {
                this.projects = projects;
            },
            error: (err) => {
                console.error('Error loading projects:', err);
                this.errorMessage = 'Failed to load projects.';
            }
        });
    }

    loadOrganizationMembers() {
        this.authService.getOrganizationMembers().subscribe({
            next: (members) => {
                this.organizationMembers = members;
            },
            error: (err) => {
                console.error('Error loading organization members:', err);
                this.errorMessage = 'Failed to load organization members.';
            }
        });
    }

    createTask() {
        if (this.taskForm.valid) {
            this.isSubmitting = true;
            this.errorMessage = '';

            console.log('Form value being sent:', this.taskForm.value);
            console.log('Form value JSON:', JSON.stringify(this.taskForm.value));

            this.taskService.createTask(this.taskForm.value).subscribe({
                next: (task) => {
                    console.log('Task created:', task);
                    this.router.navigate(['/tasks']);
                },
                error: (err) => {
                    console.error('Error creating task:', err);
                    this.errorMessage = err.error?.detail || 'Failed to create task.';
                    this.isSubmitting = false;
                }
            });
        }
    }
}

import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule, FormBuilder, FormGroup, Validators } from '@angular/forms';
import { ActivatedRoute, Router, RouterModule } from '@angular/router';
import { TaskService, Task } from '../../services/task';
import { ProjectService, Project } from '../../services/project';
import { AuthService } from '../../services/auth';

@Component({
    selector: 'app-task-edit',
    standalone: true,
    imports: [CommonModule, ReactiveFormsModule, RouterModule],
    templateUrl: './task-edit.html',
})
export class TaskEdit implements OnInit {
    task: Task | null = null;
    projects: Project[] = [];
    organizationMembers: any[] = [];
    isLoading = true;
    errorMessage = '';
    taskForm: FormGroup;

    constructor(
        private route: ActivatedRoute,
        private router: Router,
        private taskService: TaskService,
        private projectService: ProjectService,
        private authService: AuthService,
        private fb: FormBuilder
    ) {
        this.taskForm = this.fb.group({
            title: ['', Validators.required],
            description: [''],
            project: ['', Validators.required],
            assigned_to_id: [''],
            status: ['Open'],
            priority: ['Medium']
        });
    }

    ngOnInit() {
        const id = this.route.snapshot.paramMap.get('id');
        if (id) {
            this.loadTask(id);
            this.loadProjects();
            this.loadOrganizationMembers();
        } else {
            this.errorMessage = 'Invalid task ID';
            this.isLoading = false;
        }
    }

    loadTask(id: string) {
        this.taskService.getTask(id).subscribe({
            next: (task) => {
                this.task = task;
                this.taskForm.patchValue({
                    title: task.title,
                    description: task.description,
                    status: task.status,
                    priority: task.priority,
                    project: task.project,
                    assigned_to_id: task.assigned_to_id || ''
                });
                this.isLoading = false;
            },
            error: (err) => {
                console.error('Error loading task:', err);
                this.errorMessage = 'Failed to load task.';
                this.isLoading = false;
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
            }
        });
    }

    onSubmit() {
        if (!this.task || !this.taskForm.valid) return;

        this.taskService.updateTask(this.task.id, this.taskForm.value).subscribe({
            next: () => {
                this.router.navigate(['/tasks', this.task!.id]);
            },
            error: (err) => {
                console.error('Error updating task:', err);
                this.errorMessage = 'Failed to update task.';
            }
        });
    }
}

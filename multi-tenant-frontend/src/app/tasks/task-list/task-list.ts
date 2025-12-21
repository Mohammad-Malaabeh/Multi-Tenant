import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Router } from '@angular/router';
import { TaskService, Task } from '../../services/task';
import { OrganizationService } from '../../services/organization';
import { AuthService } from '../../services/auth';

@Component({
    selector: 'app-task-list',
    standalone: true,
    imports: [CommonModule, RouterModule],
    templateUrl: './task-list.html',
    styleUrl: './task-list.scss'
})
export class TaskList implements OnInit {
    tasks: Task[] = [];
    isLoading = true;
    errorMessage = '';

    constructor(
        private taskService: TaskService,
        private organizationService: OrganizationService,
        private authService: AuthService,
        private router: Router
    ) { }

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

        this.loadTasks();
    }

    loadTasks() {
        this.isLoading = true;
        this.errorMessage = '';

        this.taskService.getTasks().subscribe({
            next: (tasks) => {
                this.tasks = tasks;
                this.isLoading = false;
            },
            error: (err) => {
                console.error('Error loading tasks:', err);
                this.errorMessage = 'Failed to load tasks.';
                this.isLoading = false;
            }
        });
    }
}

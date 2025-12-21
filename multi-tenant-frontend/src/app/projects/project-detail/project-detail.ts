import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Router, ActivatedRoute } from '@angular/router';
import { ProjectService } from '../../services/project';
import { TaskService } from '../../services/task';
import { MatDialog } from '@angular/material/dialog';
import { MatButtonModule } from '@angular/material/button';
import { MatDialogModule } from '@angular/material/dialog';
import { ConfirmDialogComponent } from '../../shared/confirm-dialog/confirm-dialog.component';

@Component({
    selector: 'app-project-detail',
    standalone: true,
    imports: [CommonModule, RouterModule, MatButtonModule, MatDialogModule],
    templateUrl: './project-detail.html',
    styleUrl: './project-detail.scss'
})
export class ProjectDetail implements OnInit {
    project: any = null;
    tasks: any[] = [];
    isLoading = true;
    tasksLoading = false;
    errorMessage = '';

    constructor(
        private projectService: ProjectService,
        private taskService: TaskService,
        private route: ActivatedRoute,
        private router: Router,
        private dialog: MatDialog
    ) { }

    ngOnInit() {
        const id = this.route.snapshot.paramMap.get('id');
        if (id) {
            this.loadProject(id);
            this.loadTasks(id);
        }
    }

    loadProject(id: string) {
        this.isLoading = true;
        this.errorMessage = '';

        this.projectService.getProject(id).subscribe({
            next: (project) => {
                this.project = project;
                this.isLoading = false;
            },
            error: (err) => {
                console.error('Error loading project:', err);
                this.errorMessage = 'Failed to load project details.';
                this.isLoading = false;
            }
        });
    }

    loadTasks(projectId: string) {
        this.tasksLoading = true;

        this.taskService.getTasks().subscribe({
            next: (tasks) => {
                // Filter tasks by project ID
                this.tasks = tasks.filter((task: any) => task.project === projectId);
                this.tasksLoading = false;
            },
            error: (err) => {
                console.error('Error loading tasks:', err);
                this.tasksLoading = false;
            }
        });
    }

    deleteProject() {
        const dialogRef = this.dialog.open(ConfirmDialogComponent, {
            data: {
                title: 'Delete Project',
                message: `Are you sure you want to delete "${this.project.name}"?`,
                confirmText: 'Delete',
                cancelText: 'Cancel'
            }
        });

        dialogRef.afterClosed().subscribe(result => {
            if (result) {
                this.projectService.deleteProject(this.project.id).subscribe({
                    next: () => {
                        console.log('Project deleted successfully');
                        this.router.navigate(['/projects']);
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

import { Component, OnInit, ViewChild } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, Router, RouterModule } from '@angular/router';
import { TaskService, Task } from '../../services/task';
import { CommentList } from '../../components/comment-list/comment-list';
import { CommentForm } from '../../components/comment-form/comment-form';
import { AttachmentUpload } from '../../components/attachment-upload/attachment-upload';
import { MatDialog } from '@angular/material/dialog';
import { MatButtonModule } from '@angular/material/button';
import { MatDialogModule } from '@angular/material/dialog';
import { ConfirmDialogComponent } from '../../shared/confirm-dialog/confirm-dialog.component';

@Component({
    selector: 'app-task-detail',
    standalone: true,
    imports: [CommonModule, RouterModule, CommentList, CommentForm, AttachmentUpload, MatButtonModule, MatDialogModule],
    templateUrl: './task-detail.html',
})
export class TaskDetail implements OnInit {
    @ViewChild(CommentList) commentList!: CommentList;

    task: Task | null = null;
    isLoading = true;
    errorMessage = '';

    constructor(
        private route: ActivatedRoute,
        private router: Router,
        private taskService: TaskService,
        private dialog: MatDialog
    ) { }

    ngOnInit() {
        const id = this.route.snapshot.paramMap.get('id');
        if (id) {
            this.loadTask(id);
        } else {
            this.errorMessage = 'Invalid task ID';
            this.isLoading = false;
        }
    }

    loadTask(id: string) {
        this.taskService.getTask(id).subscribe({
            next: (task) => {
                this.task = task;
                this.isLoading = false;
            },
            error: (err) => {
                console.error('Error loading task:', err);
                this.errorMessage = 'Failed to load task.';
                this.isLoading = false;
            }
        });
    }

    deleteTask() {
        if (!this.task) {
            return;
        }

        const dialogRef = this.dialog.open(ConfirmDialogComponent, {
            data: {
                title: 'Delete Task',
                message: 'Are you sure you want to delete this task?',
                confirmText: 'Delete',
                cancelText: 'Cancel',
                confirmColor: 'warning',
                cancelColor: 'default'
            }
        });

        dialogRef.afterClosed().subscribe(result => {
            if (result) {
                this.taskService.deleteTask(this.task!.id).subscribe({
                    next: () => {
                        this.router.navigate(['/tasks']);
                    },
                    error: (err) => {
                        console.error('Error deleting task:', err);
                        this.errorMessage = 'Failed to delete task.';
                    }
                });
            }
        });
    }

    onCommentCreated() {
        // Reload comments by accessing the child component
        if (this.commentList) {
            this.commentList.loadComments();
        }
    }

    onAttachmentUploaded() {
        // Nothing specific to do, attachment component handles its own refresh
    }
}

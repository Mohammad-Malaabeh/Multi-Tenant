import { Component, Input, Output, EventEmitter, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { type Comment as CommentType, CommentService } from '../../services/comment';
import { AuthService } from '../../services/auth';
import { MatDialog } from '@angular/material/dialog';
import { MatButtonModule } from '@angular/material/button';
import { MatDialogModule } from '@angular/material/dialog';
import { ConfirmDialogComponent } from '../../shared/confirm-dialog/confirm-dialog.component';

@Component({
    selector: 'app-comment-list',
    imports: [CommonModule, FormsModule, MatButtonModule, MatDialogModule],
    templateUrl: './comment-list.html',
    styleUrl: './comment-list.scss',
})
export class CommentList implements OnInit {
    @Input() taskId!: string;
    @Output() commentDeleted = new EventEmitter<string>();

    comments: CommentType[] = [];
    loading = false;
    error: string | null = null;
    editingCommentId: string | null = null;
    editContent = '';
    currentUserId: string | null = null;
    showEditModal = false;

    constructor(
        private commentService: CommentService,
        private authService: AuthService,
        private dialog: MatDialog
    ) { }

    ngOnInit() {
        this.loadComments();
        this.authService.currentUser$.subscribe(user => {
            this.currentUserId = user?.id || null;
        });
    }

    loadComments() {
        this.loading = true;
        this.error = null;
        console.log('Loading comments for task:', this.taskId);
        this.commentService.getComments(this.taskId).subscribe({
            next: (response: any) => {
                console.log('Received response:', response);
                // Handle paginated response - extract results array
                if (response && response.results) {
                    this.comments = Array.isArray(response.results) ? response.results : [];
                } else if (Array.isArray(response)) {
                    this.comments = response;
                } else {
                    this.comments = [];
                }
                console.log('Comments array length:', this.comments.length);
                this.loading = false;
            },
            error: (err) => {
                this.error = 'Failed to load comments';
                this.loading = false;
                this.comments = [];
                console.error('Error loading comments:', err);
            }
        });
    }

    canEditComment(comment: CommentType): boolean {
        return this.currentUserId === comment.author.id;
    }

    startEdit(comment: CommentType) {
        this.editingCommentId = comment.id;
        this.editContent = comment.content;
        this.showEditModal = true;
    }

    cancelEdit() {
        this.editingCommentId = null;
        this.editContent = '';
        this.showEditModal = false;
    }

    saveEdit(commentId: string) {
        if (!this.editContent.trim()) {
            return;
        }

        this.commentService.updateComment(commentId, { content: this.editContent }).subscribe({
            next: (updatedComment) => {
                const index = this.comments.findIndex(c => c.id === commentId);
                if (index !== -1) {
                    this.comments[index] = updatedComment;
                }
                this.cancelEdit();
            },
            error: (err) => {
                console.error('Error updating comment:', err);
                alert('Failed to update comment');
            }
        });
    }

    deleteComment(commentId: string) {
        const dialogRef = this.dialog.open(ConfirmDialogComponent, {
            data: {
                title: 'Delete Comment',
                message: 'Are you sure you want to delete this comment?',
                confirmText: 'Delete',
                cancelText: 'Cancel',
                confirmColor: 'primary',
                cancelColor: 'default'
            }
        });

        dialogRef.afterClosed().subscribe(result => {
            if (result) {
                this.commentService.deleteComment(commentId).subscribe({
                    next: () => {
                        this.comments = this.comments.filter(c => c.id !== commentId);
                        this.commentDeleted.emit(commentId);
                    },
                    error: (err) => {
                        console.error('Error deleting comment:', err);
                        alert('Failed to delete comment');
                    }
                });
            }
        });
    }

    getAuthorName(comment: CommentType): string {
        if (comment.author.first_name || comment.author.last_name) {
            return `${comment.author.first_name} ${comment.author.last_name}`.trim();
        }
        return comment.author.email;
    }

    formatDate(dateString: string): string {
        const date = new Date(dateString);
        const now = new Date();
        const diffMs = now.getTime() - date.getTime();
        const diffMins = Math.floor(diffMs / 60000);

        if (diffMins < 1) return 'Just now';
        if (diffMins < 60) return `${diffMins} minute${diffMins > 1 ? 's' : ''} ago`;

        const diffHours = Math.floor(diffMins / 60);
        if (diffHours < 24) return `${diffHours} hour${diffHours > 1 ? 's' : ''} ago`;

        const diffDays = Math.floor(diffHours / 24);
        if (diffDays < 7) return `${diffDays} day${diffDays > 1 ? 's' : ''} ago`;

        return date.toLocaleDateString();
    }

    truncateContent(content: string, maxLength: number = 255): string {
        if (content.length <= maxLength) {
            return content;
        }
        return content.substring(0, maxLength) + '...';
    }
}

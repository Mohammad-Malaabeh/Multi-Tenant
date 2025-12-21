import { Component, Input, Output, EventEmitter } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { CommentService } from '../../services/comment';

@Component({
    selector: 'app-comment-form',
    imports: [CommonModule, FormsModule],
    templateUrl: './comment-form.html',
    styleUrl: './comment-form.scss',
})
export class CommentForm {
    @Input() taskId!: string;
    @Output() commentCreated = new EventEmitter<void>();

    content = '';
    submitting = false;
    error: string | null = null;

    constructor(private commentService: CommentService) { }

    submitComment() {
        if (!this.content.trim()) {
            return;
        }

        this.submitting = true;
        this.error = null;

        this.commentService.createComment({
            task: this.taskId,
            content: this.content
        }).subscribe({
            next: () => {
                this.content = '';
                this.submitting = false;
                this.commentCreated.emit();
            },
            error: (err) => {
                this.error = 'Failed to post comment';
                this.submitting = false;
                console.error('Error creating comment:', err);
            }
        });
    }
}

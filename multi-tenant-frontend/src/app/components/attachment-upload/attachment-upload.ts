import { Component, Input, Output, EventEmitter, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Attachment, AttachmentService } from '../../services/attachment';
import { MatDialog } from '@angular/material/dialog';
import { MatButtonModule } from '@angular/material/button';
import { MatDialogModule } from '@angular/material/dialog';
import { ConfirmDialogComponent } from '../../shared/confirm-dialog/confirm-dialog.component';

@Component({
    selector: 'app-attachment-upload',
    imports: [CommonModule, MatButtonModule, MatDialogModule],
    templateUrl: './attachment-upload.html',
    styleUrl: './attachment-upload.scss',
})
export class AttachmentUpload implements OnInit {
    @Input() taskId!: string;
    @Output() attachmentUploaded = new EventEmitter<void>();

    attachments: Attachment[] = [];
    uploading = false;
    error: string | null = null;
    downloadingAttachments: Set<string> = new Set();

    constructor(
        public attachmentService: AttachmentService,
        private dialog: MatDialog
    ) { }

    ngOnInit() {
        this.loadAttachments();
    }

    loadAttachments() {
        this.attachmentService.getAttachments(this.taskId).subscribe({
            next: (response: any) => {
                // Handle paginated response - extract results array
                if (response && response.results) {
                    this.attachments = Array.isArray(response.results) ? response.results : [];
                } else if (Array.isArray(response)) {
                    this.attachments = response;
                } else {
                    this.attachments = [];
                }
            },
            error: (err) => {
                console.error('Error loading attachments:', err);
                this.attachments = [];
            }
        });
    }

    onFileSelected(event: Event) {
        const input = event.target as HTMLInputElement;
        if (!input.files || input.files.length === 0) {
            return;
        }

        const file = input.files[0];
        this.uploadFile(file);
    }

    uploadFile(file: File) {
        this.uploading = true;
        this.error = null;

        console.log('Uploading file for task:', this.taskId);
        this.attachmentService.uploadAttachment(file, this.taskId).subscribe({
            next: (attachment) => {
                this.attachments.push(attachment);
                this.uploading = false;
                this.attachmentUploaded.emit();
            },
            error: (err) => {
                console.error('Error uploading file:', err);
                console.error('Error details:', err.error);

                // Extract error message from various possible structures
                let errorMsg = 'Failed to upload file';
                if (err.error) {
                    if (typeof err.error === 'string') {
                        errorMsg = err.error;
                    } else if (err.error.detail) {
                        errorMsg = err.error.detail;
                    } else if (err.error.file && err.error.file[0]) {
                        errorMsg = err.error.file[0];
                    } else if (err.error.task && err.error.task[0]) {
                        errorMsg = err.error.task[0];
                    } else if (err.error.non_field_errors && err.error.non_field_errors[0]) {
                        errorMsg = err.error.non_field_errors[0];
                    }
                }

                this.error = errorMsg;
                this.uploading = false;
            }
        });
    }

    deleteAttachment(attachmentId: string) {
        const dialogRef = this.dialog.open(ConfirmDialogComponent, {
            data: {
                title: 'Delete Attachment',
                message: 'Are you sure you want to delete this attachment?',
                confirmText: 'Delete',
                cancelText: 'Cancel'
            }
        });

        dialogRef.afterClosed().subscribe(result => {
            if (result) {
                this.attachmentService.deleteAttachment(attachmentId).subscribe({
                    next: () => {
                        this.attachments = this.attachments.filter(a => a.id !== attachmentId);
                    },
                    error: (err) => {
                        alert('Failed to delete attachment');
                        console.error('Error deleting attachment:', err);
                    }
                });
            }
        });
    }

    downloadAttachment(attachment: Attachment) {
        // Add this attachment to downloading set
        this.downloadingAttachments.add(attachment.id);
        
        try {
            this.attachmentService.downloadAttachment(attachment);
            
            // Remove from downloading set after a short delay to show success feedback
            setTimeout(() => {
                this.downloadingAttachments.delete(attachment.id);
            }, 1500);
        } catch (error) {
            console.error('Error downloading attachment:', error);
            this.downloadingAttachments.delete(attachment.id);
        }
    }

    isDownloading(attachmentId: string): boolean {
        return this.downloadingAttachments.has(attachmentId);
    }
}

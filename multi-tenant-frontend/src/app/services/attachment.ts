import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';

export interface Attachment {
    id: string;
    task?: string;
    comment?: string;
    organization: string;
    file: string;
    file_name: string;
    file_type: string;
    file_size: number;
    thumbnail?: string;
    uploaded_by: {
        id: string;
        email: string;
        first_name: string;
        last_name: string;
    };
    uploaded_at: string;
}

@Injectable({
    providedIn: 'root',
})
export class AttachmentService {
    private apiUrl = `${environment.apiUrl}/attachments`;

    constructor(private http: HttpClient) { }

    getAttachments(taskId?: string, commentId?: string): Observable<Attachment[]> {
        let url = this.apiUrl + '/';
        const params: string[] = [];

        if (taskId) params.push(`task=${taskId}`);
        if (commentId) params.push(`comment=${commentId}`);

        if (params.length > 0) {
            url += '?' + params.join('&');
        }

        return this.http.get<Attachment[]>(url);
    }

    getAttachment(id: string): Observable<Attachment> {
        return this.http.get<Attachment>(`${this.apiUrl}/${id}/`);
    }

    uploadAttachment(file: File, taskId?: string, commentId?: string): Observable<Attachment> {
        const formData = new FormData();
        formData.append('file', file);

        if (taskId) {
            formData.append('task', taskId);
        }
        if (commentId) {
            formData.append('comment', commentId);
        }

        return this.http.post<Attachment>(this.apiUrl + '/', formData);
    }

    deleteAttachment(id: string): Observable<void> {
        return this.http.delete<void>(`${this.apiUrl}/${id}/`);
    }

    getDownloadUrl(attachment: Attachment): string {
        // Return the file URL - in production this might be a signed URL
        return attachment.file;
    }

    downloadAttachment(attachment: Attachment): void {
        // Use the download endpoint for proper file serving with authentication
        const url = `${this.apiUrl}/${attachment.id}/download/`;
        
        // Create a temporary link with proper authentication
        this.http.get(url, { responseType: 'blob' }).subscribe({
            next: (blob: Blob) => {
                const downloadUrl = window.URL.createObjectURL(blob);
                const link = document.createElement('a');
                link.href = downloadUrl;
                link.download = attachment.file_name || 'download';
                document.body.appendChild(link);
                link.click();
                document.body.removeChild(link);
                window.URL.revokeObjectURL(downloadUrl);
            },
            error: (error) => {
                console.error('Error downloading attachment:', error);
                // Fallback to direct link method if blob method fails
                const fallbackLink = document.createElement('a');
                fallbackLink.href = url;
                fallbackLink.download = attachment.file_name || 'download';
                document.body.appendChild(fallbackLink);
                fallbackLink.click();
                document.body.removeChild(fallbackLink);
            }
        });
    }

    getThumbnailUrl(attachment: Attachment): string | undefined {
        return attachment.thumbnail;
    }

    isImage(attachment: Attachment): boolean {
        return attachment.file_type?.startsWith('image/') || false;
    }

    formatFileSize(bytes: number): string {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
    }
}

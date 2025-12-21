import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';

export interface Comment {
    id: string;
    task: string;
    organization: string;
    author: {
        id: string;
        email: string;
        first_name: string;
        last_name: string;
    };
    content: string;
    created_at: string;
    updated_at: string;
}

interface CreateCommentData {
    task: string;
    content: string;
}

interface UpdateCommentData {
    content: string;
}

@Injectable({
    providedIn: 'root',
})
export class CommentService {
    private apiUrl = `${environment.apiUrl}/comments`;

    constructor(private http: HttpClient) { }

    getComments(taskId?: string): Observable<Comment[]> {
        const url = taskId ? `${this.apiUrl}/?task=${taskId}` : `${this.apiUrl}/`;
        return this.http.get<Comment[]>(url);
    }

    getComment(id: string): Observable<Comment> {
        return this.http.get<Comment>(`${this.apiUrl}/${id}/`);
    }

    createComment(data: CreateCommentData): Observable<Comment> {
        return this.http.post<Comment>(this.apiUrl + '/', data);
    }

    updateComment(id: string, data: UpdateCommentData): Observable<Comment> {
        return this.http.patch<Comment>(`${this.apiUrl}/${id}/`, data);
    }

    deleteComment(id: string): Observable<void> {
        return this.http.delete<void>(`${this.apiUrl}/${id}/`);
    }
}

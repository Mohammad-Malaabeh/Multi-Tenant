import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';
import { OrganizationService } from './organization';

export interface Task {
    id: string;
    title: string;
    description: string;
    status: string;
    priority: string;
    project: string;
    project_name?: string;
    assigned_to: string;
    assigned_to_id?: string;
    created_by: string;
    created_at: string;
    updated_at: string;
}

interface CreateTaskData {
    title: string;
    description?: string;
    project: string;
    assigned_to_id?: string;
    status?: string;
    priority?: string;
}

@Injectable({
    providedIn: 'root',
})
export class TaskService {
    private apiUrl = `${environment.apiUrl}/tasks`;

    constructor(private http: HttpClient, private organizationService: OrganizationService) { }

    getTasks(): Observable<Task[]> {
        return this.http.get<Task[]>(this.apiUrl + '/');
    }

    createTask(data: CreateTaskData): Observable<Task> {
        return this.http.post<Task>(this.apiUrl + '/', data);
    }

    getTask(id: string): Observable<Task> {
        return this.http.get<Task>(`${this.apiUrl}/${id}/`);
    }

    updateTask(id: string, data: Partial<CreateTaskData>): Observable<Task> {
        return this.http.patch<Task>(`${this.apiUrl}/${id}/`, data);
    }

    deleteTask(id: string): Observable<void> {
        return this.http.delete<void>(`${this.apiUrl}/${id}/`);
    }
}

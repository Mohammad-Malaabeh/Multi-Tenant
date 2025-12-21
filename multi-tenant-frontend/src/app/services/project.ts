import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';

export interface Project {
    id: string;
    name: string;
    description: string;
    organization: string;
    created_by: string;
    created_at: string;
    updated_at: string;
}

interface CreateProjectData {
    name: string;
    description?: string;
}

@Injectable({
    providedIn: 'root',
})
export class ProjectService {
    private apiUrl = `${environment.apiUrl}/projects`;

    constructor(private http: HttpClient) { }

    getProjects(): Observable<Project[]> {
        return this.http.get<Project[]>(this.apiUrl + '/');
    }

    createProject(data: CreateProjectData): Observable<Project> {
        return this.http.post<Project>(this.apiUrl + '/', data);
    }

    getProject(id: string): Observable<Project> {
        return this.http.get<Project>(`${this.apiUrl}/${id}/`);
    }

    updateProject(id: string, data: Partial<CreateProjectData>): Observable<Project> {
        return this.http.patch<Project>(`${this.apiUrl}/${id}/`, data);
    }

    deleteProject(id: string): Observable<void> {
        return this.http.delete<void>(`${this.apiUrl}/${id}/`);
    }
}

import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, BehaviorSubject } from 'rxjs';
import { tap } from 'rxjs/operators';

export interface Organization {
    id: string;
    name: string;
    slug: string;
    owner: string;
    owner_email: string;
    member_count: number;
    created_at: string;
    updated_at: string;
}

interface CreateOrganizationData {
    name: string;
    slug: string;
}

interface JoinOrganizationData {
    slug: string;
}

interface CreateJoinRequestData {
    organization_slug: string;
    message?: string;
}

export interface JoinRequest {
    id: string;
    organization: {
        id: string;
        name: string;
        slug: string;
    };
    user: {
        id: string;
        email: string;
        first_name?: string;
        last_name?: string;
    };
    status: 'PENDING' | 'APPROVED' | 'REJECTED';
    message: string;
    requested_at: string;
    reviewed_at?: string;
    reviewed_by?: {
        id: string;
        email: string;
        first_name?: string;
        last_name?: string;
    };
    review_message: string;
}

import { environment } from '../../environments/environment';

@Injectable({
    providedIn: 'root',
})
export class OrganizationService {
    private apiUrl = `${environment.apiUrl}/organizations`;
    private currentOrganizationSubject = new BehaviorSubject<Organization | null>(null);
    public currentOrganization$ = this.currentOrganizationSubject.asObservable();

    constructor(private http: HttpClient) {
        // Load current organization from localStorage if exists
        const savedOrg = localStorage.getItem('current_organization');
        if (savedOrg) {
            this.currentOrganizationSubject.next(JSON.parse(savedOrg));
        }
    }

    getOrganizations(): Observable<Organization[]> {
        return this.http.get<Organization[]>(this.apiUrl + '/');
    }

    createOrganization(data: CreateOrganizationData): Observable<Organization> {
        return this.http.post<Organization>(this.apiUrl + '/', data).pipe(
            tap(org => {
                // Automatically set as current organization after creation
                this.setCurrentOrganization(org);
            })
        );
    }

    joinOrganization(slug: string): Observable<Organization> {
        return this.http.post<Organization>(`${this.apiUrl}/join/`, { slug }).pipe(
            tap(org => {
                // Automatically set as current organization after joining
                this.setCurrentOrganization(org);
            })
        );
    }

    createJoinRequest(data: CreateJoinRequestData): Observable<JoinRequest> {
        return this.http.post<JoinRequest>(`${environment.apiUrl}/join-requests/request/`, data);
    }

    getJoinRequests(): Observable<JoinRequest[]> {
        return this.http.get<JoinRequest[]>(`${environment.apiUrl}/join-requests/`);
    }

    reviewJoinRequest(requestId: string, status: string, reviewMessage: string = ''): Observable<JoinRequest> {
        return this.http.post<JoinRequest>(`${environment.apiUrl}/join-requests/${requestId}/review/`, {
            status,
            review_message: reviewMessage
        });
    }

    addMember(organizationId: string, email: string, role: string = 'MEMBER'): Observable<any> {
        return this.http.post(`${this.apiUrl}/${organizationId}/add-member/`, { email, role });
    }

    removeMember(organizationId: string, userId: string): Observable<any> {
        return this.http.post(`${this.apiUrl}/${organizationId}/remove-member/`, { user_id: userId });
    }

    editMemberRole(organizationId: string, userId: string, newRole: string): Observable<any> {
        return this.http.post(`${this.apiUrl}/${organizationId}/edit-member-role/`, { 
            user_id: userId, 
            role: newRole 
        });
    }

    getMembers(organizationId: string): Observable<any[]> {
        return this.http.get<any[]>(`${this.apiUrl}/${organizationId}/members/`);
    }

    setCurrentOrganization(org: Organization | null): void {
        this.currentOrganizationSubject.next(org);
        if (org) {
            localStorage.setItem('current_organization', JSON.stringify(org));
        } else {
            localStorage.removeItem('current_organization');
        }
    }

    getCurrentOrganizationValue(): Organization | null {
        return this.currentOrganizationSubject.value;
    }
}

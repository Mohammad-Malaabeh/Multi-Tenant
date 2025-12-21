import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable, BehaviorSubject, tap } from 'rxjs';
import { Router } from '@angular/router';
import { environment } from '../../environments/environment';

interface User {
    id: string;
    email: string;
    first_name: string;
    last_name: string;
}

interface LoginResponse {
    access: string;
    refresh: string;
    user: User;
}

interface RegisterData {
    email: string;
    first_name: string;
    last_name: string;
    password1: string;
    password2: string;
}

@Injectable({
    providedIn: 'root',
})
export class AuthService {
    private apiUrl = environment.apiUrl;
    private currentUserSubject = new BehaviorSubject<User | null>(null);
    public currentUser$ = this.currentUserSubject.asObservable();

    constructor(private http: HttpClient, private router: Router) {
        // Check if user is already logged in
        const token = this.getToken();
        if (token) {
            this.loadCurrentUser();
        }
    }

    login(email: string, password: string): Observable<LoginResponse> {
        return this.http.post<LoginResponse>(`${this.apiUrl}/auth/login/`, {
            email,
            password
        }).pipe(
            tap(response => {
                this.setToken(response.access, response.refresh);
                this.currentUserSubject.next(response.user);
            })
        );
    }

    signup(data: RegisterData): Observable<any> {
        return this.http.post(`${this.apiUrl}/auth/register/`, data);
    }

    logout(): void {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        this.currentUserSubject.next(null);
        this.router.navigate(['/accounts/login']);
    }

    getCurrentUser(): Observable<User> {
        return this.http.get<User>(`${this.apiUrl}/auth/user/`).pipe(
            tap(user => this.currentUserSubject.next(user))
        );
    }

    updateProfile(profileData: { first_name: string; last_name: string }): Observable<User> {
        return this.http.patch<User>(`${this.apiUrl}/auth/user/`, profileData).pipe(
            tap(user => this.currentUserSubject.next(user))
        );
    }

    changePassword(passwordData: { current_password: string; new_password: string }): Observable<any> {
        return this.http.post(`${this.apiUrl}/auth/change-password/`, passwordData);
    }

    changeEmail(emailData: { new_email: string; password: string }): Observable<User> {
        return this.http.post<User>(`${this.apiUrl}/auth/change-email/`, emailData).pipe(
            tap(user => this.currentUserSubject.next(user))
        );
    }

    getOrganizationMembers(): Observable<any[]> {
        return this.http.get<any[]>(`${this.apiUrl}/auth/organization-members/`);
    }

    deleteAccount(password: string): Observable<any> {
        return this.http.post(`${this.apiUrl}/auth/delete-account/`, { password });
    }

    loadCurrentUser(): void {
        this.getCurrentUser().subscribe({
            error: () => {
                // Token is invalid, clear it silently without redirecting
                this.clearTokens();
            }
        });
    }

    private clearTokens(): void {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        this.currentUserSubject.next(null);
    }

    isAuthenticated(): boolean {
        return !!this.getToken();
    }

    getToken(): string | null {
        return localStorage.getItem('access_token');
    }

    getRefreshToken(): string | null {
        return localStorage.getItem('refresh_token');
    }

    private setToken(access: string, refresh: string): void {
        localStorage.setItem('access_token', access);
        localStorage.setItem('refresh_token', refresh);
    }

    getCurrentUserValue(): User | null {
        return this.currentUserSubject.value;
    }
}

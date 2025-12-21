import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule, FormBuilder, FormGroup, Validators } from '@angular/forms';
import { Router, RouterModule } from '@angular/router';
import { AuthService } from '../../services/auth';

@Component({
    selector: 'app-login',
    imports: [CommonModule, ReactiveFormsModule, RouterModule],
    templateUrl: './login.html',
    styleUrl: './login.scss',
})
export class Login {
    loginForm: FormGroup;
    errorMessage: string = '';
    isLoading: boolean = false;

    constructor(
        private fb: FormBuilder,
        private router: Router,
        private authService: AuthService
    ) {
        this.loginForm = this.fb.group({
            email: ['', [Validators.required, Validators.email]],
            password: ['', Validators.required]
        });
    }

    onSubmit() {
        if (this.loginForm.valid) {
            this.isLoading = true;
            this.errorMessage = '';

            const { email, password } = this.loginForm.value;
            this.authService.login(email, password).subscribe({
                next: (response) => {
                    console.log('Login successful:', response.user);
                    this.router.navigate(['/organizations']);
                },
                error: (error) => {
                    console.error('Login error:', error);
                    this.isLoading = false;
                    if (error.status === 401) {
                        this.errorMessage = 'Invalid email or password.';
                    } else if (error.error?.detail) {
                        this.errorMessage = error.error.detail;
                    } else {
                        this.errorMessage = 'An error occurred during login. Please try again.';
                    }
                }
            });
        }
    }
}

import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule, FormBuilder, FormGroup, Validators } from '@angular/forms';
import { Router, RouterModule } from '@angular/router';
import { AuthService } from '../../services/auth';

@Component({
    selector: 'app-signup',
    imports: [CommonModule, ReactiveFormsModule, RouterModule],
    templateUrl: './signup.html',
    styleUrl: './signup.scss',
})
export class Signup {
    signupForm: FormGroup;
    errorMessage: string = '';
    isLoading: boolean = false;

    constructor(
        private fb: FormBuilder,
        private router: Router,
        private authService: AuthService
    ) {
        this.signupForm = this.fb.group({
            email: ['', [Validators.required, Validators.email]],
            first_name: ['', Validators.required],
            last_name: ['', Validators.required],
            password1: ['', [Validators.required, Validators.minLength(8)]],
            password2: ['', Validators.required]
        }, { validators: this.passwordMatchValidator });
    }

    passwordMatchValidator(g: FormGroup) {
        return g.get('password1')?.value === g.get('password2')?.value
            ? null : { 'mismatch': true };
    }

    onSubmit() {
        if (this.signupForm.valid) {
            this.isLoading = true;
            this.errorMessage = '';

            this.authService.signup(this.signupForm.value).subscribe({
                next: (response) => {
                    console.log('Signup successful:', response);
                    alert('Account created successfully! Please login.');
                    this.router.navigate(['/accounts/login']);
                },
                error: (error) => {
                    console.error('Signup error:', error);
                    this.isLoading = false;
                    if (error.error) {
                        // Extract error messages from response
                        const errors = error.error;
                        if (typeof errors === 'object') {
                            this.errorMessage = Object.values(errors).flat().join(' ');
                        } else {
                            this.errorMessage = errors;
                        }
                    } else {
                        this.errorMessage = 'An error occurred during signup. Please try again.';
                    }
                }
            });
        }
    }
}

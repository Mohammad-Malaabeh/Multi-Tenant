import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule, FormBuilder, FormGroup, Validators } from '@angular/forms';
import { Router } from '@angular/router';
import { AuthService } from '../../services/auth';
import { MatDialog } from '@angular/material/dialog';
import { MatButtonModule } from '@angular/material/button';
import { MatDialogModule } from '@angular/material/dialog';
import { ConfirmDialogComponent } from '../../shared/confirm-dialog/confirm-dialog.component';

@Component({
    selector: 'app-profile',
    standalone: true,
    imports: [CommonModule, ReactiveFormsModule, MatButtonModule, MatDialogModule],
    templateUrl: './profile.html',
    styleUrl: './profile.scss'
})
export class Profile implements OnInit {
    user: any = null;
    isLoading = true;
    errorMessage = '';

    profileForm: FormGroup;
    emailForm: FormGroup;
    passwordForm: FormGroup;
    deleteForm: FormGroup;

    profileSuccess = false;
    profileError = '';
    emailSuccess = false;
    emailError = '';
    passwordSuccess = false;
    passwordError = '';
    deleteError = '';
    emailChanged = false;

    constructor(
        private authService: AuthService,
        private router: Router,
        private fb: FormBuilder,
        private dialog: MatDialog
    ) {
        this.profileForm = this.fb.group({
            first_name: [''],
            last_name: [''],
            email: ['', [Validators.required, Validators.email]]
        });

        this.emailForm = this.fb.group({
            new_email: ['', [Validators.required, Validators.email]],
            password: ['', Validators.required]
        });

        this.passwordForm = this.fb.group({
            current_password: ['', Validators.required],
            new_password: ['', [Validators.required, Validators.minLength(8)]],
            confirm_password: ['', Validators.required]
        }, { validators: this.passwordMatchValidator });

        this.deleteForm = this.fb.group({
            password: ['', Validators.required]
        });
    }

    ngOnInit() {
        if (!this.authService.isAuthenticated()) {
            this.router.navigate(['/accounts/login']);
            return;
        }

        this.loadUserProfile();
    }

    loadUserProfile() {
        this.isLoading = true;
        this.errorMessage = '';

        this.authService.currentUser$.subscribe({
            next: (user) => {
                console.log('Loading user profile:', user);
                this.user = user;
                if (user) {
                    this.profileForm.patchValue({
                        first_name: user.first_name || '',
                        last_name: user.last_name || '',
                        email: user.email || ''
                    });
                    console.log('Form patched with user data:', {
                        first_name: user.first_name,
                        last_name: user.last_name,
                        email: user.email
                    });
                }
                this.isLoading = false;
            },
            error: (err) => {
                console.error('Error loading user profile:', err);
                this.errorMessage = 'Failed to load user profile.';
                this.isLoading = false;
            }
        });
    }

    passwordMatchValidator(form: FormGroup) {
        const newPassword = form.get('new_password');
        const confirmPassword = form.get('confirm_password');

        if (newPassword && confirmPassword && newPassword.value !== confirmPassword.value) {
            return { passwordMismatch: true };
        }
        return null;
    }

    updateProfile() {
        if (this.profileForm.valid) {
            this.profileSuccess = false;
            this.profileError = '';

            const profileData = {
                first_name: this.profileForm.value.first_name,
                last_name: this.profileForm.value.last_name,
                email: this.profileForm.value.email
            };

            console.log('Updating profile with:', profileData);

            // Check if email changed
            const emailChanged = this.user && this.user.email !== this.profileForm.value.email;
            
            if (emailChanged) {
                // For email changes, we need password confirmation
                const password = prompt('For security, please enter your current password to change your email address:');
                if (!password) {
                    return; // User cancelled
                }
                
                const emailData = {
                    new_email: this.profileForm.value.email,
                    password: password
                };

                this.authService.changeEmail(emailData).subscribe({
                    next: (user) => {
                        console.log('Email changed successfully:', user);
                        this.updateProfileSuccess(user);
                    },
                    error: (err) => {
                        console.error('Error changing email:', err);
                        this.profileError = err.error?.error || 'Failed to change email. Please check your password and try again.';
                    }
                });
            } else {
                // Regular profile update (name changes only)
                this.authService.updateProfile(profileData).subscribe({
                    next: (user) => {
                        console.log('Profile updated successfully:', user);
                        this.updateProfileSuccess(user);
                    },
                    error: (err) => {
                        console.error('Error updating profile:', err);
                        this.profileError = 'Failed to update profile. Please try again.';
                    }
                });
            }
        }
    }

    private updateProfileSuccess(user: any) {
        console.log('Previous user data:', this.user);
        
        this.user = user;
        this.profileSuccess = true;
        this.profileForm.markAsPristine();
        
        console.log('Updated user data:', this.user);
        
        // Force change detection and refresh
        setTimeout(() => {
            this.authService.loadCurrentUser();
            console.log('Refreshed user data from backend');
        }, 100);
    }

    changeEmail() {
        if (this.emailForm.valid) {
            this.emailSuccess = false;
            this.emailError = '';

            const emailData = {
                new_email: this.emailForm.value.new_email,
                password: this.emailForm.value.password
            };

            this.authService.changeEmail(emailData).subscribe({
                next: (user) => {
                    console.log('Email changed successfully:', user);
                    
                    // Update the user data first
                    this.user = user;
                    this.emailSuccess = true;
                    this.emailChanged = true;  // Set flag to indicate email was changed
                    this.emailForm.reset();
                    
                    // Update the profile form with new email (this will update the display)
                    this.profileForm.patchValue({
                        email: user.email
                    });
                    
                    console.log('Updated profile form with new email:', user.email);
                    
                    // Clear the flag after a delay
                    setTimeout(() => {
                        this.emailChanged = false;
                    }, 3000);
                    
                    // Force refresh to ensure consistency
                    setTimeout(() => {
                        this.authService.loadCurrentUser();
                    }, 100);
                },
                error: (err) => {
                    console.error('Error changing email:', err);
                    this.emailError = err.error?.error || 'Failed to change email. Please try again.';
                }
            });
        }
    }

    changePassword() {
        if (this.passwordForm.valid) {
            this.passwordSuccess = false;
            this.passwordError = '';

            const passwordData = {
                current_password: this.passwordForm.value.current_password,
                new_password: this.passwordForm.value.new_password
            };

            this.authService.changePassword(passwordData).subscribe({
                next: () => {
                    this.passwordSuccess = true;
                    this.passwordForm.reset();
                },
                error: (err) => {
                    console.error('Error changing password:', err);
                    this.passwordError = err.error?.error || 'Failed to change password. Please try again.';
                }
            });
        }
    }

    deleteAccount() {
        if (this.deleteForm.valid) {
            this.deleteError = '';

            const dialogRef = this.dialog.open(ConfirmDialogComponent, {
                data: {
                    title: 'Delete Account',
                    message: 'Are you sure you want to delete your account? This action cannot be undone.',
                    confirmText: 'Delete Account',
                    cancelText: 'Cancel'
                }
            });

            dialogRef.afterClosed().subscribe(result => {
                if (result) {
                    this.authService.deleteAccount(this.deleteForm.value.password).subscribe({
                        next: () => {
                            // After successful deletion, logout and redirect to signup
                            this.authService.logout();
                            this.router.navigate(['/accounts/signup']);
                        },
                        error: (err) => {
                            console.error('Error deleting account:', err);
                            this.deleteError = err.error?.error || 'Failed to delete account. Please try again.';
                        }
                    });
                }
            });
        }
    }
}

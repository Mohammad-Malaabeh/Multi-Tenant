import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule, ReactiveFormsModule } from '@angular/forms';
import { FormBuilder, FormGroup, Validators } from '@angular/forms';
import { RouterModule } from '@angular/router';
import { OrganizationService, Organization, JoinRequest } from '../../services/organization';
import { NotificationService } from '../../services/notification';

@Component({
    selector: 'app-organization-list',
    imports: [CommonModule, ReactiveFormsModule, RouterModule],
    templateUrl: './organization-list.html',
    styleUrl: './organization-list.scss',
})
export class OrganizationList implements OnInit {
    organizations: Organization[] = [];
    createForm: FormGroup;
    joinRequestForm: FormGroup;
    isLoading: boolean = false;
    errorMessage: string = '';
    successMessage: string = '';
    joinRequests: JoinRequest[] = [];
    showJoinRequestForm: boolean = false;

    constructor(
        private fb: FormBuilder,
        private organizationService: OrganizationService,
        private notificationService: NotificationService
    ) {
        this.createForm = this.fb.group({
            name: ['', Validators.required],
            slug: ['', Validators.required]
        });

        this.joinRequestForm = this.fb.group({
            organization_slug: ['', Validators.required],
            message: ['']
        });
    }

    ngOnInit() {
        this.loadOrganizations();
        this.loadJoinRequests();
    }

    loadOrganizations() {
        this.isLoading = true;
        this.organizationService.getOrganizations().subscribe({
            next: (orgs) => {
                this.organizations = orgs;
                this.isLoading = false;
            },
            error: (error) => {
                console.error('Error loading organizations:', error);
                this.isLoading = false;
                if (error.status === 401) {
                    // User is not authenticated, redirect to login
                    this.errorMessage = 'Please log in to view organizations.';
                    // Optionally redirect to login
                    // window.location.href = '/accounts/login';
                } else {
                    this.errorMessage = 'Failed to load organizations.';
                }
            }
        });
    }

    onCreate() {
        if (this.createForm.valid) {
            this.isLoading = true;
            this.errorMessage = '';
            this.successMessage = '';

            this.organizationService.createOrganization(this.createForm.value).subscribe({
                next: (org) => {
                    console.log('Organization created:', org);
                    this.successMessage = 'Organization created successfully!';
                    this.createForm.reset();
                    this.loadOrganizations();
                },
                error: (error) => {
                    console.error('Error creating organization:', error);
                    console.error('Error details:', error.error);
                    this.isLoading = false;
                    if (error.error) {
                        const errors = error.error;
                        console.log('Error object:', errors);
                        if (typeof errors === 'object') {
                            const errorMessages = Object.entries(errors).map(([key, value]) => {
                                if (Array.isArray(value)) {
                                    return `${key}: ${value.join(', ')}`;
                                }
                                return `${key}: ${value}`;
                            });
                            this.errorMessage = errorMessages.join(' | ');
                        } else {
                            this.errorMessage = String(errors);
                        }
                    } else {
                        this.errorMessage = 'Failed to create organization.';
                    }
                }
            });
        }
    }

    onCreateJoinRequest() {
        if (this.joinRequestForm.valid) {
            this.isLoading = true;
            this.errorMessage = '';
            this.successMessage = '';

            this.organizationService.createJoinRequest({
                organization_slug: this.joinRequestForm.value.organization_slug,
                message: this.joinRequestForm.value.message
            }).subscribe({
                next: (request) => {
                    console.log('Join request created:', request);
                    this.successMessage = 'Join request sent successfully! The organization owner/admin will review your request.';
                    this.joinRequestForm.reset();
                    this.showJoinRequestForm = false;
                    this.loadJoinRequests();
                },
                error: (error) => {
                    console.error('Error creating join request:', error);
                    console.error('Error details:', error.error);
                    this.isLoading = false;
                    if (error.error?.detail) {
                        this.errorMessage = error.error.detail;
                    } else if (error.error) {
                        const errors = error.error;
                        console.log('Error object:', errors);
                        if (typeof errors === 'object') {
                            const errorMessages = Object.entries(errors).map(([key, value]) => {
                                if (Array.isArray(value)) {
                                    return `${key}: ${value.join(', ')}`;
                                }
                                return `${key}: ${value}`;
                            });
                            this.errorMessage = errorMessages.join(' | ');
                        } else {
                            this.errorMessage = String(errors);
                        }
                    } else {
                        this.errorMessage = 'Failed to send join request.';
                    }
                }
            });
        }
    }

    loadJoinRequests() {
        this.organizationService.getJoinRequests().subscribe({
            next: (requests) => {
                this.joinRequests = requests;
            },
            error: (error) => {
                console.error('Error loading join requests:', error);
            }
        });
    }

    reviewJoinRequest(requestId: string, status: 'APPROVED' | 'REJECTED', reviewMessage?: string) {
        this.isLoading = true;
        this.errorMessage = '';
        this.successMessage = '';

        this.organizationService.reviewJoinRequest(requestId, status, reviewMessage).subscribe({
            next: (request) => {
                console.log('Join request reviewed:', request);
                // Refresh join requests list to show updated status
                this.loadJoinRequests();
                // Refresh notifications to show new notification for the user
                this.notificationService.loadNotifications();
                this.successMessage = `Join request ${status.toLowerCase()} successfully!`;
                this.isLoading = false;
            },
            error: (error) => {
                console.error('Error reviewing join request:', error);
                this.errorMessage = 'Failed to review join request.';
                this.isLoading = false;
            }
        });
    }

    toggleJoinRequestForm() {
        this.showJoinRequestForm = !this.showJoinRequestForm;
        this.errorMessage = '';
        this.successMessage = '';
    }
}

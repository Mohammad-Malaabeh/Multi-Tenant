import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router, RouterModule } from '@angular/router';
import { FormBuilder, FormGroup, ReactiveFormsModule, Validators } from '@angular/forms';
import { ProjectService } from '../../services/project';

@Component({
    selector: 'app-project-create',
    standalone: true,
    imports: [CommonModule, RouterModule, ReactiveFormsModule],
    templateUrl: './project-create.html',
    styleUrl: './project-create.scss'
})
export class ProjectCreate {
    createForm: FormGroup;
    isLoading = false;
    errorMessage = '';

    constructor(
        private fb: FormBuilder,
        private router: Router,
        private projectService: ProjectService
    ) {
        this.createForm = this.fb.group({
            name: ['', [Validators.required]],
            description: [''],
        });
    }

    onSubmit() {
        if (this.createForm.valid) {
            this.isLoading = true;
            this.errorMessage = '';

            this.projectService.createProject(this.createForm.value).subscribe({
                next: (project) => {
                    this.isLoading = false;
                    this.router.navigate(['/projects']);
                },
                error: (err) => {
                    console.error('Error creating project:', err);
                    this.isLoading = false;

                    if (err.error?.detail) {
                        this.errorMessage = err.error.detail;
                    } else if (err.error) {
                        const errors = err.error;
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
                        this.errorMessage = 'Failed to create project.';
                    }
                }
            });
        }
    }
}

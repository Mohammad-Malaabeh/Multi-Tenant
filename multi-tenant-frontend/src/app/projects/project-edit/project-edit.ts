import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule, FormBuilder, FormGroup, Validators } from '@angular/forms';
import { RouterModule, Router, ActivatedRoute } from '@angular/router';
import { ProjectService } from '../../services/project';

@Component({
    selector: 'app-project-edit',
    standalone: true,
    imports: [CommonModule, ReactiveFormsModule, RouterModule],
    templateUrl: './project-edit.html',
    styleUrl: './project-edit.scss'
})
export class ProjectEdit implements OnInit {
    projectForm: FormGroup;
    project: any = null;
    projectId: string = '';
    isLoading = true;
    isSubmitting = false;
    errorMessage = '';

    constructor(
        private fb: FormBuilder,
        private projectService: ProjectService,
        private route: ActivatedRoute,
        private router: Router
    ) {
        this.projectForm = this.fb.group({
            name: ['', Validators.required],
            description: ['', [Validators.maxLength(1500)]]
        });
    }

    ngOnInit() {
        const id = this.route.snapshot.paramMap.get('id');
        if (id) {
            this.projectId = id;
            this.loadProject(id);
        }
    }

    loadProject(id: string) {
        this.isLoading = true;
        this.errorMessage = '';

        this.projectService.getProject(id).subscribe({
            next: (project) => {
                this.project = project;
                this.projectForm.patchValue({
                    name: project.name,
                    description: project.description
                });
                this.isLoading = false;
            },
            error: (err) => {
                console.error('Error loading project:', err);
                this.errorMessage = 'Failed to load project details.';
                this.isLoading = false;
            }
        });
    }

    updateProject() {
        if (this.projectForm.valid) {
            this.isSubmitting = true;
            this.errorMessage = '';

            this.projectService.updateProject(this.projectId, this.projectForm.value).subscribe({
                next: (project) => {
                    console.log('Project updated:', project);
                    this.router.navigate(['/projects', this.projectId]);
                },
                error: (err) => {
                    console.error('Error updating project:', err);
                    this.errorMessage = err.error?.detail || 'Failed to update project.';
                    this.isSubmitting = false;
                }
            });
        }
    }
}

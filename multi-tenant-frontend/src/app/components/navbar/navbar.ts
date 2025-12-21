import { Component, OnInit, OnDestroy } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { AuthService } from '../../services/auth';
import { OrganizationService } from '../../services/organization';
import { ProjectService } from '../../services/project';
import { NotificationService } from '../../services/notification';
import { NotificationIcon } from '../notification-icon/notification-icon';
import { Subscription } from 'rxjs';

@Component({
  selector: 'app-navbar',
  imports: [CommonModule, RouterModule, NotificationIcon],
  templateUrl: './navbar.html',
  styleUrl: './navbar.scss',
})
export class Navbar implements OnInit, OnDestroy {
  isAuthenticated = false;
  currentUser: any = null;
  currentOrganization: any = null;
  organizations: any[] = [];
  projects: any[] = [];
  private authSubscription: Subscription | undefined;
  private orgSubscription: Subscription | undefined;

  constructor(
    private authService: AuthService,
    private organizationService: OrganizationService,
    private projectService: ProjectService,
    private notificationService: NotificationService
  ) { }

  ngOnInit() {
    this.authSubscription = this.authService.currentUser$.subscribe(user => {
      this.isAuthenticated = !!user;
      this.currentUser = user;
      if (this.isAuthenticated) {
        this.loadOrganizations();
        // Load projects if organization is already selected
        if (this.currentOrganization) {
          this.loadProjects();
        }
      } else {
        this.organizations = [];
        this.currentOrganization = null;
        this.projects = [];
      }
    });

    this.orgSubscription = this.organizationService.currentOrganization$.subscribe(org => {
      this.currentOrganization = org;
      // Only load projects if user is authenticated
      if (org && this.isAuthenticated) {
        this.loadProjects();
      } else {
        this.projects = [];
      }
    });
  }

  loadOrganizations() {
    this.organizationService.getOrganizations().subscribe({
      next: (orgs) => {
        this.organizations = orgs;
      },
      error: (err) => console.error('Failed to load organizations in navbar', err)
    });
  }

  loadProjects() {
    this.projectService.getProjects().subscribe({
      next: (projects) => {
        this.projects = projects;
      },
      error: (err) => console.error('Failed to load projects in navbar', err)
    });
  }

  ngOnDestroy() {
    if (this.authSubscription) {
      this.authSubscription.unsubscribe();
    }
    if (this.orgSubscription) {
      this.orgSubscription.unsubscribe();
    }
  }

  logout() {
    this.authService.logout();
    this.organizationService.setCurrentOrganization(null);
  }
}

import { HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { OrganizationService } from '../services/organization';

export const organizationInterceptor: HttpInterceptorFn = (req, next) => {
    const organizationService = inject(OrganizationService);
    const currentOrg = organizationService.getCurrentOrganizationValue();

    // Skip adding organization header for auth endpoints (login, signup, etc.)
    // and for organization list/create/join endpoints
    const isAuthEndpoint = req.url.includes('/api/auth/');
    const isOrgManagementEndpoint = req.url.includes('/api/organizations');

    // Only add header if there's a current organization, it's an API call,
    // and it's not an auth or org management endpoint
    if (currentOrg && req.url.includes('/api/') && !isAuthEndpoint && !isOrgManagementEndpoint) {
        const clonedRequest = req.clone({
            setHeaders: {
                'X-Organization-Slug': currentOrg.slug
            }
        });
        return next(clonedRequest);
    }

    return next(req);
};

import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router, ActivatedRoute } from '@angular/router';
import { BillingService } from '../../services/billing';

@Component({
    selector: 'app-billing-dashboard',
    imports: [CommonModule],
    templateUrl: './billing-dashboard.html',
    styleUrl: './billing-dashboard.scss',
})
export class BillingDashboard implements OnInit {
    verifying = false;
    verificationMessage = '';

    constructor(
        private router: Router,
        private route: ActivatedRoute,
        private billingService: BillingService
    ) { }

    ngOnInit() {
        this.route.queryParams.subscribe(params => {
            const sessionId = params['session_id'];
            if (sessionId) {
                this.verifySession(sessionId);
            }
        });
    }

    verifySession(sessionId: string) {
        this.verifying = true;
        this.verificationMessage = 'Verifying subscription...';

        // Remove the query param from URL so we don't re-verify on refresh
        this.router.navigate([], {
            queryParams: {
                session_id: null
            },
            queryParamsHandling: 'merge'
        });

        this.billingService.verifyCheckoutSession(sessionId).subscribe({
            next: (res) => {
                this.verifying = false;
                if (res.status === 'success') {
                    this.verificationMessage = 'Plan updated successfully! Refreshing...';
                    // Reload the page to show updated billing info
                    setTimeout(() => {
                        window.location.reload();
                    }, 1500);
                } else {
                    this.verificationMessage = 'Subscription pending...';
                }
            },
            error: (err) => {
                this.verifying = false;
                this.verificationMessage = 'Verification failed. Please check your billing status.';
                console.error('Verification error', err);
            }
        });
    }

    navigateToBilling() {
        this.router.navigate(['/billing/plan']);
    }

    navigateToAnalytics() {
        this.router.navigate(['/billing/analytics']);
    }
}

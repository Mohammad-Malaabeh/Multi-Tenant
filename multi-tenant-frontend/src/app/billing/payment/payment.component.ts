import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, Router, RouterModule } from '@angular/router';
import { BillingService, Plan } from '../../services/billing';

@Component({
    selector: 'app-payment',
    imports: [CommonModule, RouterModule],
    templateUrl: './payment.component.html',
    styleUrl: './payment.component.scss',
    standalone: true
})
export class PaymentComponent implements OnInit {
    plan: Plan | null = null;
    planId: string = '';
    loading = true;
    processing = false;
    errorMessage: string | null = null;
    selectedInterval: 'month' | 'year' = 'month';

    constructor(
        private route: ActivatedRoute,
        private router: Router,
        private billingService: BillingService
    ) { }

    ngOnInit() {
        // Get plan ID from route
        this.planId = this.route.snapshot.paramMap.get('planId') || '';

        if (!this.planId) {
            this.errorMessage = 'No plan selected';
            this.loading = false;
            return;
        }

        this.loadPlanDetails();
    }

    loadPlanDetails() {
        this.loading = true;
        this.errorMessage = null;

        this.billingService.getAvailablePlans().subscribe({
            next: (plans) => {
                this.plan = plans.find(p => p.id === this.planId) || null;

                if (!this.plan) {
                    this.errorMessage = 'Plan not found';
                }
                this.loading = false;
            },
            error: (err) => {
                console.error('Failed to load plan', err);
                this.errorMessage = 'Failed to load plan details. Please try again.';
                this.loading = false;
            }
        });
    }

    get selectedPrice() {
        if (!this.plan) return null;
        return this.selectedInterval === 'month' ? this.plan.monthly_price : this.plan.annual_price;
    }

    get selectedPriceId() {
        if (!this.plan) return null;
        return this.selectedInterval === 'month' ? this.plan.monthly_price_id : this.plan.annual_price_id;
    }

    get hasMonthlyOption() {
        return this.plan?.monthly_price !== null && this.plan?.monthly_price !== undefined;
    }

    get hasAnnualOption() {
        return this.plan?.annual_price !== null && this.plan?.annual_price !== undefined;
    }

    selectInterval(interval: 'month' | 'year') {
        this.selectedInterval = interval;
    }

    proceedToPayment() {
        if (!this.plan || !this.selectedPriceId) {
            this.errorMessage = 'Unable to process payment. Please try again.';
            return;
        }

        this.processing = true;
        this.errorMessage = null;

        this.billingService.createCheckoutSession(
            this.plan.id,
            this.selectedPriceId,
            this.selectedInterval
        ).subscribe({
            next: (response) => {
                // Redirect to Stripe Checkout
                if (response.session_url) {
                    window.location.href = response.session_url;
                } else {
                    this.errorMessage = 'Failed to create checkout session';
                    this.processing = false;
                }
            },
            error: (err) => {
                console.error('Checkout error', err);
                this.errorMessage = err.error?.error || 'Failed to start checkout. Please try again.';
                this.processing = false;
            }
        });
    }

    cancel() {
        this.router.navigate(['/billing/plan']);
    }
}

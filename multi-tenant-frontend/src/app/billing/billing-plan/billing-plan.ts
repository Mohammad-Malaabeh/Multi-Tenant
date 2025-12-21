import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router, RouterModule } from '@angular/router';
import { BillingService, Plan, OrganizationBilling } from '../../services/billing';


@Component({
    selector: 'app-billing-plan',
    imports: [CommonModule, RouterModule],
    templateUrl: './billing-plan.html',
    styleUrl: './billing-plan.scss'
})
export class BillingPlan implements OnInit {
    currentBilling: OrganizationBilling | null = null;
    availablePlans: Plan[] = [];
    loading = true;

    // Expose Math to template for calculations
    readonly Math = Math;

    constructor(
        private billingService: BillingService,
        private router: Router
    ) { }


    ngOnInit() {
        this.loadBillingData();
    }

    loadBillingData() {
        this.loading = true;
        // Mock data for now since backend might not be ready
        // In a real app, we would use forkJoin to load both
        this.billingService.getCurrentBilling().subscribe(billing => {
            if (billing) {
                this.currentBilling = billing;
            }

            this.billingService.getAvailablePlans().subscribe(plans => {
                if (plans.length) {
                    this.availablePlans = plans;
                }
                this.loading = false;
            });
        });
    }

    formatBytes(bytes: number, decimals = 2) {
        if (!+bytes) return '0 Bytes';

        const k = 1024;
        const dm = decimals < 0 ? 0 : decimals;
        const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB', 'PB', 'EB', 'ZB', 'YB'];

        const i = Math.floor(Math.log(bytes) / Math.log(k));

        return `${parseFloat((bytes / Math.pow(k, i)).toFixed(dm))} ${sizes[i]}`;
    }
    upgradePlan(plan: Plan) {
        // Navigate to payment page with selected plan
        this.router.navigate(['/billing/payment', plan.id]);
    }
}

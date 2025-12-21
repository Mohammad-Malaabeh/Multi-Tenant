import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { BillingService, UsageStats } from '../../services/billing';

@Component({
    selector: 'app-billing-analytics',
    imports: [CommonModule, RouterModule],
    templateUrl: './billing-analytics.html',
    styleUrl: './billing-analytics.scss'
})
export class BillingAnalytics implements OnInit {
    usageStats: UsageStats | null = null;
    loading = true;

    constructor(private billingService: BillingService) { }

    ngOnInit() {
        this.loadAnalytics();
    }

    loadAnalytics() {
        this.loading = true;
        // Mock data for now
        this.billingService.getUsageStats().subscribe(stats => {
            if (stats) {
                this.usageStats = stats;
            }
            this.loading = false;
        });
    }
}

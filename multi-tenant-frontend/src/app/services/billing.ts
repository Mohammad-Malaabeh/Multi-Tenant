import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, of } from 'rxjs';
import { catchError, map } from 'rxjs/operators';
import { environment } from '../../environments/environment';


export interface Plan {
    id: string;
    name: string;
    slug: string;
    description: string;
    max_projects: number;
    max_members: number;
    storage_gb: number;
    is_default: boolean;
    monthly_price?: {
        amount: number;
        currency: string;
    } | null;
    annual_price?: {
        amount: number;
        currency: string;
    } | null;
    monthly_price_id?: string | null;
    annual_price_id?: string | null;
}


export interface OrganizationBilling {
    organization: string;
    current_plan: Plan | null;
    current_storage_bytes: number;
    storage_percentage_used: number;
    has_active_subscription: boolean;
    max_projects: number;
    max_members: number;
    max_storage_bytes: number;
}

export interface BillingActivity {
    id: string;
    action: string;
    description: string;
    date: string;
    user: string;
}

export interface UsageStats {
    current_projects: number;
    max_projects: number;
    current_members: number;
    max_members: number;
    current_storage_gb: number;
    max_storage_gb: number;
    storage_percentage: number;
    recent_activity: BillingActivity[];
}

@Injectable({
    providedIn: 'root',
})
export class BillingService {
    private apiUrl = environment.apiUrl.replace('/api', '') + '/billing';

    // Mock state
    private mockBillingData: OrganizationBilling = {
        organization: 'Demo Org',
        current_plan: {
            id: 'free',
            name: 'Free Plan',
            slug: 'free',
            description: 'Basic features for small teams',
            max_projects: 5,
            max_members: 5,
            storage_gb: 1,
            is_default: true
        },
        current_storage_bytes: 1024 * 1024 * 500, // 500MB
        storage_percentage_used: 50,
        has_active_subscription: true,
        max_projects: 5,
        max_members: 5,
        max_storage_bytes: 1024 * 1024 * 1024 // 1GB
    };

    private mockUsageData = {
        current_projects: 3,
        current_members: 2,
        recent_activity: [
            {
                id: '1',
                action: 'Project Created',
                description: 'New project "Marketing Campaign" created',
                date: new Date().toISOString(),
                user: 'john@example.com'
            },
            {
                id: '2',
                action: 'Member Added',
                description: 'Sarah Smith added to organization',
                date: new Date(Date.now() - 86400000).toISOString(), // 1 day ago
                user: 'admin@example.com'
            },
            {
                id: '3',
                action: 'Storage Alert',
                description: 'Storage usage reached 50%',
                date: new Date(Date.now() - 172800000).toISOString(), // 2 days ago
                user: 'System'
            },
            {
                id: '4',
                action: 'Plan Upgraded',
                description: 'Upgraded to Pro Plan',
                date: new Date(Date.now() - 604800000).toISOString(), // 1 week ago
                user: 'admin@example.com'
            }
        ]
    };

    private mockPlans: Plan[] = [
        {
            id: 'free',
            name: 'Free Plan',
            slug: 'free',
            description: 'Basic features for small teams',
            max_projects: 5,
            max_members: 5,
            storage_gb: 1,
            is_default: true,
            monthly_price: null,
            annual_price: null,
            monthly_price_id: null,
            annual_price_id: null
        },
        {
            id: 'pro',
            name: 'Pro Plan',
            slug: 'pro',
            description: 'Advanced features for growing teams',
            max_projects: 20,
            max_members: 20,
            storage_gb: 10,
            is_default: false,
            monthly_price: {
                amount: 29.99,
                currency: 'USD'
            },
            annual_price: {
                amount: 299.99,
                currency: 'USD'
            },
            monthly_price_id: 'price_pro_monthly',
            annual_price_id: 'price_pro_annual'
        },
        {
            id: 'enterprise',
            name: 'Enterprise Plan',
            slug: 'enterprise',
            description: 'Unlimited power for large organizations',
            max_projects: 100,
            max_members: 100,
            storage_gb: 100,
            is_default: false,
            monthly_price: {
                amount: 99.99,
                currency: 'USD'
            },
            annual_price: {
                amount: 999.99,
                currency: 'USD'
            },
            monthly_price_id: 'price_enterprise_monthly',
            annual_price_id: 'price_enterprise_annual'
        }
    ];

    constructor(private http: HttpClient) { }

    getCurrentBilling(): Observable<OrganizationBilling | null> {
        return this.http.get<OrganizationBilling>(`${this.apiUrl}/api/billing/`)
            .pipe(
                catchError((error: any) => {
                    console.error('Error fetching billing:', error);
                    return of(null);
                })
            );
    }

    getAvailablePlans(): Observable<Plan[]> {
        return this.http.get<Plan[]>(`${this.apiUrl}/api/plans/`)

            .pipe(
                catchError((error: any) => {
                    console.error('Error fetching plans:', error);
                    return of([]);
                })
            );
    }

    getPlanById(planId: string): Observable<Plan | null> {
        return this.getAvailablePlans().pipe(
            map((plans: Plan[]) => plans.find((p: Plan) => p.id === planId) || null)
        );
    }

    createCheckoutSession(
        planId: string,
        priceId: string,
        billingInterval: 'month' | 'year'
    ): Observable<{ session_url: string; session_id: string }> {
        return this.http.post<{ session_url: string; session_id: string }>(
            `${this.apiUrl}/api/create-checkout-session/`,
            {
                plan_id: planId,
                price_id: priceId,
                billing_interval: billingInterval
            }
        );
    }

    verifyCheckoutSession(sessionId: string): Observable<any> {
        return this.http.post(
            `${this.apiUrl}/api/verify-checkout-session/`,
            { session_id: sessionId }
        );
    }

    getUsageStats(): Observable<UsageStats | null> {
        return this.http.get<UsageStats>(`${this.apiUrl}/api/usage-stats/`)
            .pipe(
                catchError((error: any) => {
                    console.error('Error fetching usage stats:', error);
                    return of(null);
                })
            );
    }

    upgradePlan(planId: string): Observable<boolean> {
        // This is deprecated - use createCheckoutSession instead
        const plan = this.mockPlans.find(p => p.id === planId);
        if (plan) {
            this.mockBillingData.current_plan = plan;
            this.mockBillingData.max_projects = plan.max_projects;
            this.mockBillingData.max_members = plan.max_members;
            this.mockBillingData.max_storage_bytes = plan.storage_gb * 1024 * 1024 * 1024;

            // Recalculate storage percentage
            if (this.mockBillingData.max_storage_bytes > 0) {
                this.mockBillingData.storage_percentage_used = Math.round(
                    (this.mockBillingData.current_storage_bytes / this.mockBillingData.max_storage_bytes) * 100
                );
            } else {
                this.mockBillingData.storage_percentage_used = 0;
            }

            // Add activity
            this.mockUsageData.recent_activity.unshift({
                id: Date.now().toString(),
                action: 'Plan Upgraded',
                description: `Upgraded to ${plan.name}`,
                date: new Date().toISOString(),
                user: 'CurrentUser'
            });

            return of(true);
        }
        return of(false);
    }

    redirectToBillingDashboard(): void {
        const baseUrl = environment.apiUrl.replace('/api', '');
        window.location.href = `${baseUrl}/billing/`;
    }

    redirectToAnalyticsDashboard(): void {
        const baseUrl = environment.apiUrl.replace('/api', '');
        window.location.href = `${baseUrl}/billing/analytics/`;
    }
}

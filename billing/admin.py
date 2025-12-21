from django.contrib import admin
from .models import Plan, OrganizationBilling
from organizations.models import Organization                                   

class OrganizationBillingInline(admin.StackedInline):
    model = OrganizationBilling
    can_delete = False
    verbose_name_plural = 'Billing'
    fields = ('stripe_customer', 'current_subscription', 'current_plan')
    readonly_fields = ('stripe_customer', 'current_subscription')

@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'is_default', 'stripe_product', 'max_projects', 'max_members', 'storage_gb')
    list_filter = ('is_default',)
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    raw_id_fields = ('stripe_product',)                                  

                                                                                
                        
                                                              

                               
                                            
          
                                                                                          
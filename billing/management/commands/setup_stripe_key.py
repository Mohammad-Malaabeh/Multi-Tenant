from django.core.management.base import BaseCommand
from django.conf import settings
from djstripe.models import APIKey

class Command(BaseCommand):
    help = 'Setup Stripe API key from settings'

    def handle(self, *args, **options):
        secret_key = getattr(settings, "STRIPE_SECRET_KEY", None)
        live_mode = getattr(settings, "STRIPE_LIVE_MODE", False)

        if not secret_key:
            self.stdout.write(self.style.ERROR("STRIPE_SECRET_KEY not found in settings"))
            return

        if secret_key.startswith("pk_"):
            self.stdout.write(self.style.ERROR("STRIPE_SECRET_KEY appears to be a publishable key (starts with 'pk_'). It must be a secret key (starts with 'sk_'). Please check your .env file."))
            return

        # Create or update the API key
        # djstripe APIKey model has a 'secret' field which is the key itself
        # It also has a 'livemode' boolean field
        
        try:
            # Check if key already exists to avoid duplicates or errors
            if APIKey.objects.filter(secret=secret_key).exists():
                 self.stdout.write(self.style.SUCCESS(f"API Key already exists (Livemode: {live_mode})"))
                 return

            api_key, created = APIKey.objects.get_or_create(
                secret=secret_key,
                defaults={
                    'livemode': live_mode,
                    'name': 'Default Key from Settings'
                }
            )
            
            if created:
                self.stdout.write(self.style.SUCCESS(f"Successfully added Stripe API Key (Livemode: {live_mode})"))
            else:
                self.stdout.write(self.style.SUCCESS(f"Stripe API Key already exists"))
                
        except Exception as e:
             self.stdout.write(self.style.ERROR(f"Error adding API Key: {str(e)}"))

from django import forms
from .models import Organization
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit

class OrganizationForm(forms.ModelForm):
    class Meta:
        model = Organization
        fields = ['name', 'slug']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            'name',
            'slug',
            Submit('submit', 'Create Organization', css_class='btn btn-primary mt-3')
        )

    def clean_slug(self):
        slug = self.cleaned_data['slug']
        if not slug:
            slug = slugify(self.cleaned_data.get('name', ''))                                
        if Organization.objects.filter(slug=slug).exists() and not self.instance.pk:
            raise forms.ValidationError("This slug is already taken.")
        return slug

class OrganizationJoinForm(forms.Form):
    org_slug = forms.SlugField(max_length=255, label="Organization Slug",
                               help_text="Enter the slug of the organization you wish to join.")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            'org_slug',
            Submit('submit', 'Join Organization', css_class='btn btn-outline-secondary mt-3')
        )
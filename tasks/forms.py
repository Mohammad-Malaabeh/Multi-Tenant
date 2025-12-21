from django import forms
from .models import Task
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit
from django.contrib.auth import get_user_model

User = get_user_model()

class TaskForm(forms.ModelForm):
                                                                   
    assigned_to = forms.ModelChoiceField(
        queryset=User.objects.none(),                          
        required=False,
        label="Assigned To"
    )
    due_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}), required=False)


    class Meta:
        model = Task
        fields = ['title', 'description', 'status', 'priority', 'assigned_to', 'due_date']

    def __init__(self, *args, **kwargs):
        self.organization = kwargs.pop('organization', None)                               
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            'title',
            'description',
            'status',
            'priority',
            'assigned_to',
            'due_date',
            Submit('submit', 'Save Task', css_class='btn btn-primary mt-3')
        )

        if self.organization:
                                                                                              
            self.fields['assigned_to'].queryset = User.objects.filter(
                organizationmembership__organization=self.organization
            ).distinct()
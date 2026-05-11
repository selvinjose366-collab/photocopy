from django import forms
from .models import Order


class OrderForm(forms.ModelForm):
    PRINT_TYPE = [
        ('bw', 'Black & White (₹1.50 per page)'),
        ('color', 'Color (₹10 per page)'),
    ]

    total_pages = forms.IntegerField(
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'readonly': 'readonly',
            'id': 'id_total_pages'
        }),
        required=False,
        label='Total Pages in PDF'
    )

    print_type = forms.ChoiceField(
        choices=PRINT_TYPE,
        widget=forms.RadioSelect(attrs={
            'class': 'form-check-input',
        }),
        label='Select Print Type',
        required=False
    )

    class Meta:
        model = Order
        fields = ['branch', 'paper_type', 'pdf_file', 'total_pages', 'print_type']
        widgets = {
            'branch': forms.Select(attrs={'class': 'form-control', 'required': 'required'}),
            'paper_type': forms.Select(attrs={'class': 'form-control', 'required': 'required', 'id': 'id_paper_type'}),
            'pdf_file': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf',
                'id': 'pdf_file_input',
                'required': 'required'
            }),
        }

    def clean(self):
        cleaned_data = super().clean()
        pdf_file = cleaned_data.get('pdf_file')
        total_pages = cleaned_data.get('total_pages', 0)
        print_type = cleaned_data.get('print_type')

        if not pdf_file:
            raise forms.ValidationError("Please upload a PDF file.")

        if not print_type:
            raise forms.ValidationError("Please select Black & White or Color print.")

        if total_pages == 0:
            raise forms.ValidationError("Could not detect PDF pages. Please try another PDF.")

        # Set page counts based on print type
        if print_type == 'bw':
            cleaned_data['b_w_pages'] = total_pages
            cleaned_data['color_pages'] = 0
        else:
            cleaned_data['b_w_pages'] = 0
            cleaned_data['color_pages'] = total_pages

        return cleaned_data


class CustomerDetailsForm(forms.Form):
    customer_name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': 'form-control'}))
    customer_email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control'}))
    customer_phone = forms.CharField(max_length=15, widget=forms.TextInput(attrs={'class': 'form-control'}))
    customer_address = forms.CharField(widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}))


class RegistrationForm(forms.Form):
    username = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password != confirm_password:
            raise forms.ValidationError("Passwords do not match.")
        return cleaned_data


class LoginForm(forms.Form):
    username = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': 'form-control'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))
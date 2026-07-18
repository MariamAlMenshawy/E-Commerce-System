from django import forms
from .models import CustomUser,PhoneNumbers,ShippingAddresses
from django.contrib.auth.forms import UserCreationForm
from django.forms import modelformset_factory

class SignUpForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ['full_name', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)


class UserForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['full_name', 'email']


class PhoneForm(forms.ModelForm):
    class Meta:
        model = PhoneNumbers
        fields = ['phone_number']


class AddressForm(forms.ModelForm):
    class Meta:
        model = ShippingAddresses
        fields = ['country', 'city', 'street']


PhoneFormSet = modelformset_factory(PhoneNumbers,form=PhoneForm,extra=1)
AddressFormSet = modelformset_factory(ShippingAddresses,form=AddressForm,extra=1)

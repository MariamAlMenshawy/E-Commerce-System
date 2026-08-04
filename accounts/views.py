from django.shortcuts import render,redirect
from django.urls import reverse_lazy
from .forms import SignUpForm,UserForm,PhoneForm,AddressForm,PhoneFormSet,AddressFormSet
from django.contrib.auth import login as auth_login, logout 
from django.views import View
from .models import PhoneNumbers,ShippingAddresses
from django.contrib.auth.views import LoginView
from system.views import merge_session_cart

# Create your views here.

def signup(request):
    form = SignUpForm()
    if request.method == 'POST':
        form  = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request,user)
            merge_session_cart(request)
            return redirect('home')
        
    return render(request,'signup.html',{'form':form})

class CustomLoginView(LoginView):
    template_name = 'login.html'
    def form_valid(self, form):
        response = super().form_valid(form)
        merge_session_cart(self.request)
        return response

def logOut(request):
    logout(request)
    return redirect('home')

        
class UpdateProfileInfo(View):
    def get(self,request):
        user_form = UserForm(instance=request.user)
        phone_forms = PhoneFormSet(queryset=PhoneNumbers.objects.filter(user=request.user))
        address_forms = AddressFormSet(queryset=ShippingAddresses.objects.filter(user=request.user))

        context = {'user_form':user_form,'phone_forms':phone_forms,'address_forms':address_forms}
        return render(request,'profile_info.html',context)
    

    def post(self,request):
        user_form = UserForm(request.POST,instance=request.user)
        phone_forms = PhoneFormSet(request.POST,queryset=PhoneNumbers.objects.filter(user=request.user))
        address_forms = AddressFormSet(request.POST,queryset=ShippingAddresses.objects.filter(user=request.user))
        
        if user_form.is_valid() and phone_forms.is_valid() and address_forms.is_valid():
            user_form.save()

            phones = phone_forms.save(commit=False)
            for phone in phones:
                phone.user = request.user
                phone.save()

            addresses = address_forms.save(commit=False)
            for address in addresses:
                address.user = request.user
                address.save()
            
            return redirect('home')
        
        context = {'user_form':user_form,'phone_forms':phone_forms,'address_forms':address_forms}
        return render(request,'profile_info.html',context)
    

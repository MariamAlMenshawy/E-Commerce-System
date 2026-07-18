from django.shortcuts import render,get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Product,ProductVariant
import json
# Create your views here.

@login_required
def home(request):
    productVariants = ProductVariant.objects.order_by('-id')
    return render(request,'home.html',{'productVariants':productVariants})

@login_required
def product_details(request,productVariant_id):
    productVariant = get_object_or_404(ProductVariant,pk=productVariant_id)
    productVariants = ProductVariant.objects.filter(product=productVariant.product)  # هنجيب كل المنتجات اللي من نفس البرودكت 
    
    selected_color = request.GET.get('color')      #اللون اللي اليوزر هيختاره

    if selected_color:
        productVariants = productVariants.filter(color=selected_color)     # كل المنتجات اللي بنفس اللون اللي اليوزر اختاره
        productVariant = productVariants.first()
        
    colors = ProductVariant.objects.filter(product=productVariant.product).values_list('color',flat=True).distinct()   #  هنجيب الالوان بس بدون تكرار
    

    context = {
        'productVariant':productVariant,
        'productVariants':productVariants,
        'colors': colors,
        'selected_color': selected_color
    }

    return render(request,'product_details.html',context)


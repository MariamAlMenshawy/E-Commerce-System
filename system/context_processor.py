from django.db.models import Sum
from .models import Cart

def cart_count(request):
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user=request.user)
        total = cart.items.aggregate(Sum('quantity'))['quantity__sum']
        return {'cart_count': total or 0}
    
    return {'cart_count': 0}
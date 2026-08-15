from decimal import Decimal
import email
from django.contrib import messages
from django.db.models import Q
from django.shortcuts import redirect, render,get_object_or_404
from django.contrib.auth.decorators import login_required
from django.conf import settings
from .models import Category,Product,ProductVariant,Cart,CartItem,Order,OrderItem,Coupon
from accounts.models import ShippingAddresses
from django.utils import timezone
from django.contrib.auth import login,authenticate
import stripe
from django.db import transaction

# Create your views here.

def home(request):
    search = request.GET.get("search")
    category = request.GET.getlist("category")
    color = request.GET.get("color")
    size = request.GET.get("size")
    min_price = request.GET.get("min_price")
    max_price = request.GET.get("max_price")

    filters = Q()
    if search:
        filters &= Q(product__name__icontains=search)
    if category:
        filters &= Q(product__category__name__in=category)
    if color:
        filters &= Q(color__iexact=color)
    if size:
        filters &= Q(size__iexact=size)
    if min_price:
        filters &= Q(price__gte=min_price)
    if max_price:
        filters &= Q(price__lte=max_price)  

    categories = Category.objects.all()
    productVariants = (ProductVariant.objects.select_related('product').filter(filters,is_active=True).order_by('-id'))
    return render(request,'home.html',{'productVariants':productVariants,'selected_category': category, 'categories': categories})


def product_details(request,productVariant_id):
    productVariant = get_object_or_404(ProductVariant.objects.select_related("product"),pk=productVariant_id)
    product = (Product.objects.prefetch_related("product_variant").get(id=productVariant.product.id))
    productVariants = product.product_variant.all()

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


def categories(request):
    categories = Category.objects.all()
    return render(request,'categories.html',{'categories':categories})

def addToCart(request,productVariant_id):
    if request.method == "POST":
        variant = get_object_or_404(ProductVariant,pk=productVariant_id)
        quantity = int(request.POST.get('quantity',1))

        if quantity > variant.stock:
            messages.error(request,f"Only {variant.stock} items are available.")
            return redirect('product_details', productVariant_id=variant.id)

        if request.user.is_authenticated:
            cart, created=Cart.objects.get_or_create(user=request.user)
            cart_item, created = CartItem.objects.get_or_create(cart=cart,productVariant=variant,defaults={
                'quantity':quantity,
                'price':variant.price
            })

            if not created:
                new_quantity = cart_item.quantity + quantity

                if new_quantity > variant.stock:
                    messages.error(request,f"Only {variant.stock} items are available.")
                    return redirect('product_details', productVariant_id=variant.id)

                cart_item.quantity = new_quantity
                cart_item.save()

        else:    # مش عامل login
            cart = request.session.get('cart',{})   
            product_id = str(variant.id)
            if product_id in cart:  # لو اضاف نفس المنتج مرة تانية
                cart[product_id]['quantity'] += quantity
            else:
                cart[product_id] = {'quantity': quantity,'price': str(variant.price)}
            request.session['cart'] = cart

    return redirect('product_details', productVariant_id=variant.id)

def merge_session_cart(request):
    session_cart = request.session.get('cart',{})
    if not session_cart:  #لو السيشن فاضية
        return 
    
    cart, created = Cart.objects.get_or_create(user=request.user)
    for product_id,item in session_cart.items():
        variant = get_object_or_404(ProductVariant,id=product_id)
        cart_item,created = CartItem.objects.get_or_create(cart=cart,productVariant=variant,defaults={
            'quantity': item['quantity'],
            'price': variant.price
        })
    if not created:
        cart_item.quantity += item['quantity']
        cart_item.save()

    del request.session['cart']
    
@login_required
def show_cart(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_items=cart.items.select_related("productVariant","productVariant__product").order_by('-id')
    subtotal=0
    for item in cart_items:
        subtotal+=item.price * item.quantity
    addresses = ShippingAddresses.objects.filter(user=request.user)
    return render(request,'show_cart.html',{'cart_items':cart_items,'subtotal':subtotal,'addresses':addresses})


@login_required 
def update_product_in_cart(request,productVariant_id):
    if request.method == "POST":
        variant = get_object_or_404(ProductVariant,pk=productVariant_id)
        quantity = int(request.POST.get('quantity'))
        cart=Cart.objects.get(user=request.user)
        item = CartItem.objects.get(cart=cart,productVariant=variant)

        if quantity > variant.stock:
            messages.error(request,f"Only {variant.stock} items are available.")
            return redirect('show_cart')

        item.quantity = quantity
        item.save()
    return redirect('show_cart')


@login_required 
def delete_product_from_cart(request,productVariant_id):
    if request.method == "POST":
        variant = get_object_or_404(ProductVariant,pk=productVariant_id)
        cart=Cart.objects.get(user=request.user)
        item = CartItem.objects.get(cart=cart,productVariant=variant)
        item.delete()
    return redirect('show_cart')

@login_required
def add_order(request):
    if request.method == "POST":
        address_id = request.POST.get("address_id")
        address = get_object_or_404(ShippingAddresses, id=address_id, user=request.user)
        shipping_price = Order.CITY_PRICES.get(address.city, 0)
        cart = Cart.objects.get(user=request.user)
        cart_items = cart.items.select_related("productVariant")
        order = Order.objects.create(
            user=request.user,
            total_price = 0, 
            items_count = 0,
            shipping_price=shipping_price,
            shipping_address=address
        )
        total = 0 
        items_count = 0 
        for item in cart_items:

            if item.quantity > item.productVariant.stock:
                messages.error(request,f"{item.productVariant.product.name} has only "
                    f"{item.productVariant.stock} items available.")
                return redirect("show_cart")
            
            order_item = OrderItem.objects.create(
                order=order,
                productVariant=item.productVariant,
                quantity = item.quantity,
                price=item.price
            )
            total += item.price * item.quantity
            items_count += item.quantity
            order_item.save()

        order.total_price = total
        order.items_count = items_count
        order.save()
        cart_items.delete()
    return redirect('show_orders')

@login_required
def show_orders(request):
    orders = (Order.objects.select_related("coupon", "shipping_address").filter(user=request.user).order_by('-id'))
    return render(request,'show_orders.html',{'orders':orders})

@login_required        
def order_details(request,order_id):
    order = get_object_or_404(Order,pk=order_id,user=request.user)
    order_items=(order.items.select_related("productVariant","productVariant__product").order_by('-id'))
    subtotal = sum(item.price * item.quantity for item in order_items)
    total = subtotal + order.shipping_price
    discount = order.discount or Decimal("0")
    total_after_discount = max(total - discount, Decimal("0"))
    return render(request,'order_details.html',{'order':order,'order_items':order_items,'subtotal':subtotal,'total':total, "discount": discount,"total_after_discount": total_after_discount})

@login_required
def update_product_in_order(request, item_id):
    item = get_object_or_404(OrderItem,id=item_id,order__user=request.user)
    if item.order.status != "pending":
        messages.error(request,"You can't modify a paid order.")
        return redirect('order_details',order_id=item.order.id)

    if request.method == "POST":
        quantity = int(request.POST.get('quantity'))

        if quantity > item.productVariant.stock:
            messages.error(request,f"Only {item.productVariant.stock} items are available.")
            return redirect('order_details',order_id=item.order.id)

        item.quantity = quantity
        item.save()

        order = item.order
        order.items_count = sum(i.quantity for i in order.items.all())
        order.total_price = sum(i.price * i.quantity for i in order.items.all())
        order.save()

    return redirect('order_details',order_id=item.order.id)


@login_required 
def delete_product_from_order(request,item_id):
    item = get_object_or_404(OrderItem,id=item_id,order__user=request.user)
    order = item.order
    if item.order.status != "pending":
        messages.error(request,"You can't delete a paid order.")
        return redirect('order_details',order_id=item.order.id)

    if request.method == "POST":
        item.delete()
        order.items_count = sum(i.quantity for i in order.items.all())
        order.total_price = sum(i.price * i.quantity for i in order.items.all())
        order.save()

    return redirect('order_details',order_id=order.id)


@login_required
def add_coupon(request, order_id):
    order = get_object_or_404(Order,user=request.user,id=order_id)
    if request.method == "POST":
        if order.status != "pending":
            messages.error(request, "Coupon can't be applied to this order.")
            return redirect("order_details", order_id=order.id)
        
        coupon_code = request.POST.get("coupon_code")

        if order.coupon:     #لو الاوردر عنده كوبون اصلا
            messages.error(request, "This order already has a coupon.")
            return redirect("order_details", order_id=order.id)
        
        try:
            coupon = Coupon.objects.get(code=coupon_code,is_active=True)

        except Coupon.DoesNotExist:
            messages.error(request,"Invalid coupon")
            return redirect("order_details",order_id=order.id)
                
        if coupon.expire_date < timezone.now():
            messages.error(request,"Coupon expired")
            return redirect("order_details", order_id=order.id)

        used_count = Order.objects.filter(user=request.user,coupon=coupon).count()
        if coupon.per_user_limit > 0 and used_count >= coupon.per_user_limit:
            messages.error(request, "You have reached the usage limit for this coupon.")
            return redirect("order_details",order_id=order.id)

        subtotal = sum(item.price * item.quantity for item in order.items.all())

        if coupon.discount_type == "percentage":
            discount = subtotal * (coupon.discount_value / Decimal(100))

        else:
            discount = min(coupon.discount_value, subtotal)

        total_after_discount = max(subtotal+order.shipping_price-discount,Decimal(0))

        order.coupon = coupon
        order.discount = discount
        order.save()
        messages.success(request,"Coupon applied successfully")
        return redirect("order_details", order_id=order.id)
        
@login_required
def delete_order(request,order_id):
    if request.method == "POST":
        order = get_object_or_404(Order,user=request.user,id=order_id)
        order.delete()
        return redirect('show_orders')



stripe.api_key = settings.STRIPE_SECRET_KEY

@login_required
def create_checkout(request,order_id):
    order = get_object_or_404(Order,id=order_id,user=request.user)
    if request.method == "POST":
        line_items = []
        for item in order.items.select_related("productVariant","productVariant__product"):
            usd_price = item.price / 50
            line_items.append(
                {
                    "price_data": {
                        "currency": "usd",
                        "product_data": {
                            "name": item.productVariant.product.name,
                        },
                        "unit_amount": int(usd_price * 100),
                    },"quantity": item.quantity,
                })
        session = stripe.checkout.Session.create(
            payment_method_types=["card"],
            line_items=line_items,
            mode="payment",
            success_url=request.build_absolute_uri("/payment_success/"),
            cancel_url=request.build_absolute_uri("/payment_cancel/"),
        )
        request.session["order_id"] = order.id
        return redirect(session.url)
    return redirect("order_details", order_id=order.id)


@login_required
def payment_success(request):
    order_id = request.session.get("order_id")
    order = get_object_or_404(Order,id=order_id,user=request.user)
    if order.status != "paid":
        with transaction.atomic():             #نفذ كل الخطوات دي كعملية واحدة
            for item in order.items.select_related("productVariant"):
                productVariant = (
                    ProductVariant.objects
                    .select_for_update()          #تقفل المنتج مؤقتًا أثناء التعديل
                    .get(id=item.productVariant.id)
                )
                if productVariant.stock >= item.quantity:
                    productVariant.stock -= item.quantity

                    if productVariant.stock == 0:
                        productVariant.is_active = False

                    productVariant.save()
                
                else:
                    return render(request,"payment_cancel.html")
            order.status = "paid"
            order.save()
    return render(request,"payment_success.html",{'order':order})

@login_required
def payment_cancel(request):
    return render(request,"payment_cancel.html")
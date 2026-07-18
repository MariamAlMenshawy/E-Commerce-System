from django.db import models
from django.conf import settings

# Create your models here.

class Coupon(models.Model):
    DISCOUNT_TYPE=[
        ('percentage','Percentage'),
        ('flat_rate','Flat_rate')
    ]
    code=models.CharField(max_length=15,unique=True)
    discount_type=models.CharField(max_length=15,choices=DISCOUNT_TYPE)
    discount_value=models.DecimalField(max_digits=10, decimal_places=2)
    created_at=models.DateTimeField(auto_now_add=True)
    expire_date=models.DateTimeField()
    is_active=models.BooleanField(default=True)
    per_user_limit = models.PositiveIntegerField(default=0) 

    def __str__(self):
        return self.code


class Product(models.Model):
    GENDER_CHOICES = [
        ('boys', 'Boys'),
        ('girls', 'Girls'),
        ('unisex', 'Unisex'),
    ]
    name=models.CharField(max_length=50)
    description=models.TextField()
    gender=models.CharField(max_length=10,choices=GENDER_CHOICES)
    
    def __str__(self):
        return self.name
    
class ProductVariant(models.Model):
    product=models.ForeignKey(Product,on_delete=models.CASCADE,related_name='product_variant')
    image=models.ImageField(upload_to='product_images/', default='product_images/image.jpg')
    color=models.CharField(max_length=10)
    size=models.CharField(max_length=10)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock=models.PositiveBigIntegerField(default=0)

class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('shipped', 'Shipped'),
        ('delivered','Delivered')
    ]
    user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='orders')
    coupon=models.ForeignKey(Coupon,on_delete=models.SET_NULL, null=True,blank=True)
    status=models.CharField(max_length=10,choices=STATUS_CHOICES,default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(null=True)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)

class OrderItem(models.Model):
    order=models.ForeignKey(Order,on_delete=models.CASCADE)
    productVariant=models.ForeignKey(ProductVariant,on_delete=models.CASCADE)
    quantity=models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)


class Cart(models.Model):
    user=models.OneToOneField(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='cart')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(null=True)

class CartItem(models.Model):
    cart=models.ForeignKey(Cart,on_delete=models.CASCADE)
    productVariant=models.ForeignKey(ProductVariant,on_delete=models.CASCADE)
    quantity=models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)


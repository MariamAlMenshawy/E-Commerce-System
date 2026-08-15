from django.db import models
from django.conf import settings
from accounts.models import ShippingAddresses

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
    per_user_limit = models.PositiveIntegerField(default=1) 

    def __str__(self):
        return self.code


class Category(models.Model):
    name = models.CharField(max_length=50, unique=True)
    image = models.ImageField(upload_to='gender/',default='product_images/image.jpg')

    def __str__(self):
        return self.name

    
class Product(models.Model):
    name=models.CharField(max_length=50)
    description=models.TextField()
    category=models.ForeignKey(Category,on_delete=models.CASCADE,related_name='products')    

    def __str__(self):
        return self.name
    
class ProductVariant(models.Model):
    product=models.ForeignKey(Product,on_delete=models.CASCADE,related_name='product_variant')
    image=models.ImageField(upload_to='product_images/', default='product_images/image.jpg')
    color=models.CharField(max_length=10)
    size=models.CharField(max_length=10)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock=models.PositiveBigIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    def save(self, *args, **kwargs):
        if self.stock > 0:
            self.is_active = True
        elif self.stock == 0:
            self.is_active = False
        super().save(*args, **kwargs)

class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('shipped', 'Shipped'),
        ('delivered','Delivered')
    ]
    CITY_PRICES = {
        'Cairo': 50,
        'Giza': 50 ,
        'Dakahlia': 40,
        'Damietta': 40,
        'Alexandria': 60 ,
        'Sharkia': 50,
        'Qalyubia': 45,
        'Beheira': 45,
        'Menofia': 50,
        'Fayoum': 60,
        'Minya': 60,
        'Asyut': 60,
        'Sohag': 70,
        'Beni Suef': 70,
        'Red Sea': 70,
        'New Valley': 65,
        'Luxor': 80,
        'Qena': 80,
        'Aswan': 120,
        'Ismailia': 60,
        'Suez': 60,
        'North Sinai': 70,
        'South Sinai': 75,
    }
    user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='orders')
    coupon=models.ForeignKey(Coupon,on_delete=models.SET_NULL, null=True,blank=True)
    discount = models.DecimalField(max_digits=10,decimal_places=2,default=0)
    status=models.CharField(max_length=10,choices=STATUS_CHOICES,default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    items_count = models.PositiveIntegerField(default=0)
    shipping_price = models.DecimalField(max_digits=10,decimal_places=2, default=0)
    shipping_address = models.ForeignKey(ShippingAddresses,on_delete=models.PROTECT,null=True,blank=True)
    
class OrderItem(models.Model):
    order=models.ForeignKey(Order,on_delete=models.CASCADE,related_name='items')
    productVariant=models.ForeignKey(ProductVariant,on_delete=models.CASCADE)
    quantity=models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)


class Cart(models.Model):
    user=models.OneToOneField(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='cart')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class CartItem(models.Model):
    cart=models.ForeignKey(Cart,on_delete=models.CASCADE,related_name='items')
    productVariant=models.ForeignKey(ProductVariant,on_delete=models.CASCADE)
    quantity=models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)


from django.db import models
from django.contrib.auth.models import BaseUserManager, AbstractBaseUser, PermissionsMixin

# Create your models here.

class CustomUserManager(BaseUserManager):

    def create_user(self,email,password,**extra_fields):

        if not email:
            raise ValueError("User must has an email address")
        
        email = self.normalize_email(email)
        user = self.model(email = email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    

    def create_superuser(self,email,password,**extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        return self.create_user(email,password,**extra_fields)



class CustomUser(AbstractBaseUser, PermissionsMixin):

    full_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    
    objects = CustomUserManager()
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['full_name']

    def __str__(self):
        return self.email
    

class PhoneNumbers(models.Model):
    user = models.ForeignKey(CustomUser,on_delete=models.CASCADE,related_name='phones')
    phone_number = models.CharField(max_length=15)

    def __str__(self):
        return self.phone_number
    
class ShippingAddresses(models.Model):
    CITY_CHOICES = [
        ('Cairo', 'Cairo'),
        ('Giza', 'Giza'),
        ('Dakahlia', 'Dakahlia'),
        ('Damietta', 'Damietta'),
        ('Alexandria', 'Alexandria'),
        ('Sharkia', 'Sharkia'),
        ('Qalyubia', 'Qalyubia'),
        ('Beheira', 'Beheira'),
        ('Menofia', 'Menofia'),
        ('Fayoum', 'Fayoum'),
        ('Minya', 'Minya'),
        ('Asyut', 'Asyut'),
        ('Sohag', 'Sohag'),
        ('Beni Suef', 'Beni Suef'),
        ('Red Sea', 'Red Sea'),
        ('New Valley', 'New Valley'),
        ('Luxor', 'Luxor'),
        ('Qena', 'Qena'),
        ('Aswan', 'Aswan'),
        ('Ismailia', 'Ismailia'),
        ('Suez', 'Suez'),
        ('North Sinai', 'North Sinai'),
        ('South Sinai', 'South Sinai'),
    ]
    user = models.ForeignKey(CustomUser,on_delete=models.CASCADE,related_name='shipping_addresses')
    country = models.CharField(max_length=50)
    city = models.CharField(max_length=50,choices=CITY_CHOICES)
    street = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.country}, {self.city}, {self.street}"
    

    
from django.contrib import admin
from .models import Product,ProductVariant,Coupon,Order
from accounts.models import CustomUser

# Register your models here.

admin.site.site_header = "E-Commerce System"

class InlineProductVariant(admin.TabularInline):
    model = ProductVariant
    

class AddPoduct(admin.ModelAdmin):
    inlines = [InlineProductVariant]
    fields = ('name','description','gender')
    list_display_links = ['name']
    list_editable =  ('description','gender')
    list_display=  ('name','description','gender')
    list_filter =  ['gender']
    search_fields =  ('name','description','gender')

admin.site.register(Product,AddPoduct)

class AddPoductVariant(admin.ModelAdmin):
    fields = ('product','image','color','size','price','stock')
    list_editable =  ('color','size','price','stock')
    list_display=  ('product','image','color','size','price','stock')
    list_filter =  ['color','size','price']
    search_fields =  ('product','color','size','price')

admin.site.register(ProductVariant,AddPoductVariant)

admin.site.register(CustomUser)

class AddCoupon(admin.ModelAdmin):
    fields= ('code','discount_type','discount_value','expire_date','is_active','per_user_limit')
    list_editable =  ('discount_type','discount_value','expire_date','is_active','per_user_limit')
    list_display=  ('code','discount_type','discount_value','expire_date','is_active','per_user_limit')
    list_filter =  ['code','discount_type','is_active']
    search_fields =  ('code','discount_type','discount_value','is_active')

admin.site.register(Coupon,AddCoupon)


class UpdateOrder(admin.ModelAdmin):
    list_display = ('id','user','status','created_at','updated_at')
    list_editable = ('status',)
    list_filter = ('status',)

admin.site.register(Order,UpdateOrder)

from django.contrib import admin
from .models import Category, Product,ProductVariant,Coupon,Order,OrderItem
from accounts.models import CustomUser

# Register your models here.

admin.site.site_header = "E-Commerce System"

class InlineProductVariant(admin.TabularInline):
    model = ProductVariant
    
class AddCategory(admin.ModelAdmin):
    list_display = ('id', 'name', 'image')

admin.site.register(Category,AddCategory)

class AddPoduct(admin.ModelAdmin):
    inlines = [InlineProductVariant]
    fields = ('name','description','category')
    list_display_links = ['name']
    list_editable =  ('description','category')
    list_display=  ('name','description','category')
    list_filter =  ['category']
    search_fields =  ('name','description','category')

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


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('productVariant','quantity','price')
    
class UpdateOrder(admin.ModelAdmin):
    list_display = ('id','user','status','created_at','updated_at')
    list_editable = ('status',)
    list_filter = ('status',)
    inlines = [OrderItemInline]

admin.site.register(Order,UpdateOrder)

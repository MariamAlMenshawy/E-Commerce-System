from django.contrib import admin
from .models import Product,ProductVariant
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


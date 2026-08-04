from django.urls import path
from system import views


urlpatterns = [
    path('',views.home,name='home'),
    path('<int:productVariant_id>/',views.product_details,name='product_details'),
    path('categories/',views.categories,name='categories'),
    path('cart/<int:productVariant_id>/',views.addToCart,name='addToCart'),
    path('show_cart',views.show_cart,name='show_cart'),
    path('update_cart/<int:productVariant_id>/',views.update_product_in_cart,name='update_product_in_cart'),
    path('delete_cart/<int:productVariant_id>/',views.delete_product_from_cart,name='delete_product_from_cart'),
    path('add_order/',views.add_order,name='add_order'),
    path('show_orders/',views.show_orders,name='show_orders'),
    path('order_details/<int:order_id>/',views.order_details,name='order_details'),
    path('update_order/<int:item_id>/',views.update_product_in_order,name='update_product_in_order'),
    path('delete_product_from_order/<int:item_id>/',views.delete_product_from_order,name='delete_product_from_order'), 
    path('add_coupon/<int:order_id>/',views.add_coupon,name='add_coupon'),
    path('delete_order/<int:order_id>/',views.delete_order,name='delete_order'),
    path('create_checkout/<int:order_id>/',views.create_checkout,name='create_checkout'),
    path('payment_success/',views.payment_success,name='payment_success'),
    path('payment_cancel/',views.payment_cancel,name='payment_cancel'),

]
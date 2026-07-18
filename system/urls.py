from django.urls import path
from system import views


urlpatterns = [
    path('',views.home,name='home'),
    path('<int:productVariant_id>/',views.product_details,name='product_details'),
]
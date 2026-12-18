from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
]


from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    path('cart/', views.cart, name='cart'),

    path('add-to-cart/<int:item_id>/',
         views.add_to_cart, name='add_to_cart'),

    path('update-cart/<int:item_id>/',
         views.update_cart, name='update_cart'),

    path('remove-from-cart/<int:item_id>/',
         views.remove_from_cart, name='remove_from_cart'),
    path('checkout/', views.checkout, name='checkout'),

    path(
    'order-success/<uuid:order_number>/',
    views.order_success,
    name='order_success'
),
]

from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('category/<slug:slug>/', views.category_view, name='category'),
    path('book/<int:pk>/', views.book_detail_view, name='book_detail'),   
    path('signup/', views.signup_view, name='signup'),
    path('login/',  views.login_view,  name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:pk>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:pk>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/update/<int:pk>/', views.update_quantity, name='update_quantity'),
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.edit_profile_view, name='edit_profile'),
    path('profile/delete-photo/', views.delete_photo, name='delete_photo'),
    path('search/', views.search_view, name='search'),
    path('checkout/', views.checkout_view, name='checkout'),
    path('order/confirm/<int:pk>/', views.order_confirm_view, name='order_confirm'),
    path('order/<int:pk>/', views.order_detail_view, name='order_detail'),
    path('my-orders/', views.my_orders_view, name='my_orders'),
    path('buy-now/<int:pk>/', views.buy_now, name='buy_now'),
    path('order/tracking/<int:pk>/', views.order_tracking_view, name='order_tracking'),
    path('order/cancel/<int:pk>/', views.cancel_order, name='cancel_order'),
]
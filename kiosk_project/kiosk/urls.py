from django.urls import path
from . import views

urlpatterns = [
    path('', views.waiting_page, name='waiting'),
    path('pharmacy/', views.pharmacy_page, name='pharmacy'),
    path('checkout/', views.checkout, name='checkout'),
]
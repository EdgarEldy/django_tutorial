"""django_tutorial URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.urls import path
from app.views import home, orders

urlpatterns = [
    path('', home.index, name="home"),
    
    
    
    # orders view
    path('orders/', orders.index, name='orders_index'),
    path('orders/add', orders.add, name='orders_add'),
    path('orders/getProducts', orders.getProducts, name='getProducts'),
    path('orders/getUnitPrice', orders.getUnitPrice, name='getUnitPrice'),
    path('orders/store', orders.store, name='orders_store')
]

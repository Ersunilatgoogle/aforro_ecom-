"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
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


from django.contrib import admin
from django.urls import path, include
from apps.orders.views import OrderCreationView, OrderListingView 

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Existing API Endpoints
    path('api/products/', include('apps.products.urls')),
    path('api/stores/', include('apps.stores.urls')),
    path('api/orders/', OrderCreationView.as_view(), name='order-create'),
    path('api/stores/<int:store_id>/orders/', OrderListingView.as_view(), name='order-list-by-store'),
    # NEW: 2.1 Search Endpoints
    # This links the path /api/search/ to your search application
    path('api/search/', include('apps.search.urls')),
]
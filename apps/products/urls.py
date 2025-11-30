from django.urls import path
from .views import ProductListAPIView, ProductDetailAPIView # Assuming these views exist

urlpatterns = [
    # GET /api/products/
    path('', ProductListAPIView.as_view(), name='product-list'), 
    
    # GET /api/products/<uuid:pk>/
    path('<int:pk>/', ProductDetailAPIView.as_view(), name='product-detail'),
]
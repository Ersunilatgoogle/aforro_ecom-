from django.urls import path
from .views import StoreListAPIView, StoreDetailAPIView, OrderListByStoreAPIView, StoreInventoryAPIView

urlpatterns = [
    # GET /api/stores/ (List all stores)
    path('', StoreListAPIView.as_view(), name='store-list'),
    
    # GET /api/stores/<uuid:pk>/ (Retrieve specific store detail)
    path('<int:pk>/', StoreDetailAPIView.as_view(), name='store-detail'),
    
    # GET /api/stores/<uuid:store_id>/orders/ (List all orders for a store - P2.4)
    path('<int:store_id>/orders/', OrderListByStoreAPIView.as_view(), name='store-orders-list'),
    
    # GET /api/stores/<int:store_id>/inventory/ (List inventory items for a store, sorted by product title)
    path("<int:store_id>/inventory/", StoreInventoryAPIView.as_view(), name="store-inventory"),
]
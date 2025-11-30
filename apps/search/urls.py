from django.urls import path
from apps.products.views import ProductSuggestionView, ProductSearchView, ProductSearchPagination

urlpatterns = [
    # This maps the path 'suggest/' to your view.
    # The final endpoint will be /api/search/suggest/?q=<query> once included in core/urls.py.
    path('suggest/', ProductSuggestionView.as_view(), name='product-suggest'),
    path("products/", ProductSearchView.as_view(), name="product-search"),
]
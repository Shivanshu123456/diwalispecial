# ecommerce_backend/urls.py

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from store import views  # ✅ Using 'store' app directly for clarity

# --- API Routers ---
router = DefaultRouter()
router.register(r'products', views.ProductViewSet)
router.register(r'categories', views.CategoryViewSet)
router.register(r'cart', views.CartItemViewSet, basename='cart')   # ✅ Keeps basename for cart
router.register(r'orders', views.OrderViewSet, basename='order')   # ✅ Keeps basename for order
router.register(r'auth', views.AuthViewSet, basename='auth')       # ✅ Keeps basename for authentication

# --- URL Patterns ---
urlpatterns = [
    # ✅ Combined both previous and new API routes
    path('api/', include(router.urls)),                            # Keeps all API endpoints (/api/products, etc.)
    path('api/products/', views.product_list, name='product_list'), # ✅ Added product_list endpoint (JSON list)
]

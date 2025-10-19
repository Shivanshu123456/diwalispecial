from django.shortcuts import render
from django.contrib.auth import login, logout
from django.http import JsonResponse
from rest_framework import viewsets, mixins, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Category, Product, CartItem, Order, User
from ecommerce_backend.serializers import ( # CORRECTED LINE 10: Changed '..ecommerce_backend' to 'ecommerce_backend'
    CategorySerializer, ProductSerializer, CartItemSerializer, 
    OrderSerializer, RegisterSerializer, LoginSerializer, UserSerializer
)
from .permissions import IsCustomerOrReadOnly
import json # Used for request body parsing

# --- Standard Django Views (Serving Templates) ---

def index_view(request):
    """Serves the main page template."""
    return render(request, 'store/index.html')

def product_detail_view(request, pk):
    """Serves the product detail page template."""
    return render(request, 'store/product_detail.html', {'product_id': pk})

def cart_view(request):
    """Serves the cart page template."""
    return render(request, 'store/cart.html')

def checkout_view(request):
    """Serves the checkout page template."""
    return render(request, 'store/checkout.html')


# --- API ViewSets (Django REST Framework) ---

class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    """List and Retrieve Products. Read-only for customers."""
    queryset = Product.objects.all().order_by('name')
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]

class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """List and Retrieve Categories. Read-only for customers."""
    queryset = Category.objects.all().order_by('name')
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]

class CartItemViewSet(viewsets.ModelViewSet):
    """CRUD operations for Cart Items."""
    serializer_class = CartItemSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        """Returns cart items for the current user or session."""
        if self.request.user.is_authenticated:
            return CartItem.objects.filter(user=self.request.user).order_by('id')
        
        # For anonymous users using session key
        session_key = self.request.session.session_key
        if not session_key:
            return CartItem.objects.none()
        
        return CartItem.objects.filter(session_key=session_key).order_by('id')

    def perform_create(self, serializer):
        """Assigns user or session key on creation."""
        user = self.request.user
        if user.is_authenticated:
            serializer.save(user=user)
        else:
            # Session middleware ensures session_key exists
            serializer.save(session_key=self.request.session.session_key)

    def perform_update(self, serializer):
        """Check if quantity is zero to perform deletion."""
        quantity = serializer.validated_data.get('quantity')
        if quantity == 0:
            serializer.instance.delete()
        else:
            serializer.save()

class OrderViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, mixins.CreateModelMixin, viewsets.GenericViewSet):
    """List, Retrieve, and Create Orders."""
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated] # Only logged-in users can see/create orders

    def get_queryset(self):
        """Users can only see their own orders."""
        return Order.objects.filter(user=self.request.user).order_by('-created_at')

    def create(self, request, *args, **kwargs):
        """Custom create to convert cart to an order."""
        user = request.user
        cart_items = CartItem.objects.filter(user=user)

        if not cart_items.exists():
            return Response({"detail": "Your cart is empty."}, status=status.HTTP_400_BAD_REQUEST)

        # Calculate total price
        total_price = sum(item.get_total for item in cart_items)

        # Create the Order
        order = Order.objects.create(
            user=user,
            total_price=total_price,
            payment_status='pending' # Assume pending payment initially
        )

        # A real implementation would now create OrderItems, handle payment, and clear the cart.

        # Clear the user's cart
        cart_items.delete()

        serializer = self.get_serializer(order)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

# --- Authentication Views ---

class AuthViewSet(viewsets.GenericViewSet):
    """Handles User Registration, Login, and Logout."""
    permission_classes = [permissions.AllowAny]

    @action(detail=False, methods=['post'], url_path='register')
    def register(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            if user:
                # Log the user in immediately after registration
                login(request, user) 
                return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'], url_path='login')
    def login(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data
            login(request, user)
            return Response(UserSerializer(user).data, status=status.HTTP_200_OK)
        return Response({"detail": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)

    @action(detail=False, methods=['post'], url_path='logout', permission_classes=[permissions.IsAuthenticated])
    def user_logout(self, request):
        logout(request)
        return Response({"detail": "Successfully logged out"}, status=status.HTTP_200_OK)

    @action(detail=False, methods=['get'], url_path='me')
    def current_user(self, request):
        """Returns the current logged-in user's details."""
        if request.user.is_authenticated:
            return Response(UserSerializer(request.user).data)
        return Response({"detail": "Authentication credentials were not provided."}, status=status.HTTP_401_UNAUTHORIZED)



# --- Additional JSON API Endpoint (For Vite Frontend Integration) ---

def product_list(request):
    """Lightweight JSON response for all products (used by Vite frontend)."""
    products = list(Product.objects.values())
    return JsonResponse(products, safe=False)

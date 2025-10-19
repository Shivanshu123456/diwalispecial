# store/serializers.py

from rest_framework import serializers
# Corrected code for ecommerce_backend/serializers.py

# CHANGE THIS:
# from ..store.models import Category, Product, CartItem, Order, User

# TO THIS:
from store.models import Category, Product, CartItem, Order, User
from django.contrib.auth import authenticate

# --- Product and Category Serializers ---

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug']

class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = Product
        fields = ['id', 'name', 'description', 'price', 'image', 'stock', 'category', 'category_name', 'created_at']

# --- Cart Serializer ---

class CartItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True) # Nested serializer for product details
    product_id = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all(), write_only=True, source='product')
    item_total = serializers.DecimalField(source='get_total', max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = CartItem
        fields = ['id', 'product', 'product_id', 'quantity', 'item_total']
        read_only_fields = ['user', 'session_key']

# --- Order Serializer ---

class OrderSerializer(serializers.ModelSerializer):
    # order_items = OrderItemSerializer(many=True, read_only=True) # If OrderItem model is added
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Order
        fields = ['id', 'user', 'username', 'total_price', 'payment_status', 'created_at']
        read_only_fields = ['user', 'total_price', 'payment_status']

# --- Auth Serializers ---

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'role']
        read_only_fields = ['role']

class RegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password')
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        user = User.objects.create_user(
            validated_data['username'],
            validated_data['email'],
            validated_data['password']
        )
        # Set default role
        user.role = 'customer'
        user.save()
        return user

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        user = authenticate(**data)
        if user and user.is_active:
            return user
        raise serializers.ValidationError("Incorrect Credentials.")
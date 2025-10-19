# store/models.py

from django.db import models
from django.contrib.auth.models import AbstractUser

# --- Custom User Model ---
class User(AbstractUser):
    # Add a 'role' field to extend the built-in User model
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('customer', 'Customer'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='customer')
    
    def is_admin(self):
        return self.role == 'admin'

    def is_customer(self):
        return self.role == 'customer'

# --- Category Model ---
class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True) # Used for clean URLs

    class Meta:
        verbose_name_plural = 'Categories'

    def __str__(self):
        return self.name

# --- Product Model ---
class Product(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='products/', null=True, blank=True)
    stock = models.IntegerField(default=0)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

# --- CartItem Model ---
class CartItem(models.Model):
    # Link to a logged-in user OR a session key for anonymous users
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    session_key = models.CharField(max_length=40, null=True, blank=True)
    
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        if self.user:
            return f'{self.quantity} of {self.product.name} for {self.user.username}'
        return f'{self.quantity} of {self.product.name} (Session: {self.session_key[:5]}...)'
        
    @property
    def get_total(self):
        return self.product.price * self.quantity

# --- Order Model ---
class Order(models.Model):
    PAYMENT_CHOICES = (
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('failed', 'Failed'),
    )

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    payment_status = models.CharField(max_length=20, choices=PAYMENT_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Order {self.id} by {self.user.username if self.user else "Guest"}'

# The OrderItem is a common practice to store what was actually ordered (can be added later)
# class OrderItem(models.Model):
#     order = models.ForeignKey(Order, on_delete=models.CASCADE)
#     product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
#     quantity = models.IntegerField(default=0, null=True, blank=True)
#     price = models.DecimalField(max_digits=10, decimal_places=2) # Price at the time of order
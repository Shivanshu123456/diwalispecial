# store/middleware.py
from django.utils.deprecation import MiddlewareMixin

class CartSessionMiddleware(MiddlewareMixin):
    """
    Ensures every user session has a cart initialized.
    Prevents KeyError during anonymous cart usage.
    """
    def process_request(self, request):
        # Initialize a session cart if not already present
        if not request.session.get('cart'):
            request.session['cart'] = {}
        return None

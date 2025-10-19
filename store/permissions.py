from rest_framework import permissions

class IsCustomerOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow object owners (customers) to edit 
    or allow read-only access to everyone else.
    """
    def has_permission(self, request, view):
        # Allow GET, HEAD, or OPTIONS requests (read-only)
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Add logic here to check if user is a customer or a staff/admin.
        # For now, just allow authenticated users.
        return request.user and request.user.is_authenticated

    # You likely have an object-level permission check as well:
    # def has_object_permission(self, request, view, obj):
    #     if request.method in permissions.SAFE_METHODS:
    #         return True
    #     return obj.user == request.user # Example: only owner can edit
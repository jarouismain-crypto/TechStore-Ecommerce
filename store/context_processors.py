from .cart import Cart

def store_counts(request):
    return {
        'cart_count': len(Cart(request)),
        'wishlist_count': len(request.session.get('wishlist', [])),
    }

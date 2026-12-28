import json
import random
import string
from datetime import timedelta
from decimal import Decimal
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, Q, Sum
from django.db.models.functions import TruncMonth
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from .cart import Cart
from .forms import CategoryForm, CheckoutForm, ContactForm, OrderStatusForm, ProductForm, RegisterForm
from .models import Category, ContactMessage, Order, OrderItem, Product


def _staff(user):
    return user.is_authenticated and user.is_staff

staff_required = user_passes_test(_staff, login_url='login')

def home(request):
    categories = Category.objects.filter(is_active=True).annotate(product_count=Count('products', filter=Q(products__is_active=True)))[:6]
    featured = Product.objects.filter(is_active=True, featured=True)[:8]
    latest = Product.objects.filter(is_active=True).order_by('-created_at')[:8]
    return render(request, 'store/home.html', {'categories': categories, 'featured': featured, 'latest': latest})

def product_list(request, category_slug=None):
    products = Product.objects.filter(is_active=True).select_related('category')
    selected_category = None
    if category_slug:
        selected_category = get_object_or_404(Category, slug=category_slug, is_active=True)
        products = products.filter(category=selected_category)
    q = request.GET.get('q', '').strip()
    brand = request.GET.get('brand', '').strip()
    sort = request.GET.get('sort', 'featured')
    if q:
        products = products.filter(Q(name__icontains=q) | Q(description__icontains=q) | Q(brand__icontains=q) | Q(sku__icontains=q))
    if brand:
        products = products.filter(brand=brand)
    sort_map = {'price_asc': 'price', 'price_desc': '-price', 'newest': '-created_at', 'name': 'name', 'featured': '-featured'}
    products = products.order_by(sort_map.get(sort, '-featured'), '-created_at')
    categories = Category.objects.filter(is_active=True)
    brands = Product.objects.filter(is_active=True).exclude(brand='').values_list('brand', flat=True).distinct().order_by('brand')
    paginator = Paginator(products, 9)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'store/products.html', {'page_obj': page_obj, 'categories': categories, 'brands': brands, 'selected_category': selected_category, 'q': q, 'brand': brand, 'sort': sort})

def product_detail(request, slug):
    product = get_object_or_404(Product.objects.select_related('category'), slug=slug, is_active=True)
    related = Product.objects.filter(category=product.category, is_active=True).exclude(pk=product.pk)[:4]
    return render(request, 'store/product_detail.html', {'product': product, 'related': related})

@require_POST
def cart_add(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    if not product.in_stock:
        messages.error(request, 'Ce produit est en rupture de stock.')
        return redirect(product.get_absolute_url())
    try:
        quantity = max(1, int(request.POST.get('quantity', 1)))
    except ValueError:
        quantity = 1
    Cart(request).add(product, min(quantity, product.stock))
    messages.success(request, f'{product.name} ajouté au panier.')
    return redirect(request.POST.get('next') or 'cart_detail')

def cart_detail(request):
    return render(request, 'store/cart.html', {'cart': Cart(request)})

@require_POST
def cart_update(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    try:
        quantity = int(request.POST.get('quantity', 1))
    except ValueError:
        quantity = 1
    cart = Cart(request)
    if quantity <= 0:
        cart.remove(product)
    else:
        cart.add(product, min(quantity, product.stock or 1), override=True)
    return redirect('cart_detail')

@require_POST
def cart_remove(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    Cart(request).remove(product)
    messages.info(request, 'Produit retiré du panier.')
    return redirect('cart_detail')

def wishlist(request):
    ids = request.session.get('wishlist', [])
    products = Product.objects.filter(id__in=ids, is_active=True)
    return render(request, 'store/wishlist.html', {'products': products})

@require_POST
def wishlist_toggle(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    ids = request.session.get('wishlist', [])
    if product.id in ids:
        ids.remove(product.id)
        messages.info(request, 'Produit retiré des favoris.')
    else:
        ids.append(product.id)
        messages.success(request, 'Produit ajouté aux favoris.')
    request.session['wishlist'] = ids
    return redirect(request.POST.get('next') or product.get_absolute_url())

def register(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, 'Votre compte a été créé avec succès.')
        return redirect('home')
    return render(request, 'registration/register.html', {'form': form})

@login_required
def checkout(request):
    cart = Cart(request)
    if len(cart) == 0:
        messages.warning(request, 'Votre panier est vide.')
        return redirect('products')
    initial = {'full_name': request.user.get_full_name(), 'email': request.user.email}
    form = CheckoutForm(request.POST or None, initial=initial)
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            for item in cart:
                product = Product.objects.select_for_update().get(pk=item['product'].pk)
                if item['quantity'] > product.stock:
                    messages.error(request, f'Stock insuffisant pour {product.name}.')
                    return redirect('cart_detail')
            ref = 'TS-' + timezone.now().strftime('%y%m%d') + '-' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))
            order = form.save(commit=False)
            order.user = request.user
            order.reference = ref
            order.subtotal = cart.subtotal()
            order.shipping = cart.shipping()
            order.total = cart.total()
            order.save()
            for item in cart:
                product = Product.objects.select_for_update().get(pk=item['product'].pk)
                OrderItem.objects.create(order=order, product=product, product_name=product.name, price=item['price'], quantity=item['quantity'])
                product.stock -= item['quantity']
                product.save(update_fields=['stock'])
            cart.clear()
        messages.success(request, 'Votre commande a été enregistrée.')
        return redirect('order_success', reference=order.reference)
    return render(request, 'store/checkout.html', {'form': form, 'cart': cart})

@login_required
def order_success(request, reference):
    order = get_object_or_404(Order, reference=reference)
    if order.user != request.user and not request.user.is_staff:
        raise Http404
    return render(request, 'store/order_success.html', {'order': order})

@login_required
def my_orders(request):
    orders = request.user.orders.prefetch_related('items')
    return render(request, 'store/my_orders.html', {'orders': orders})

@login_required
def order_detail(request, reference):
    order = get_object_or_404(Order.objects.prefetch_related('items'), reference=reference)
    if order.user != request.user and not request.user.is_staff:
        raise Http404
    return render(request, 'store/order_detail.html', {'order': order})

def about(request):
    return render(request, 'store/about.html')

def contact(request):
    form = ContactForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Votre message a bien été envoyé.')
        return redirect('contact')
    return render(request, 'store/contact.html', {'form': form})

@staff_required
def dashboard(request):
    total_revenue = Order.objects.exclude(status='cancelled').aggregate(v=Sum('total'))['v'] or 0
    low_stock = Product.objects.filter(is_active=True, stock__lte=5).order_by('stock')[:6]
    recent_orders = Order.objects.select_related('user')[:8]
    month_data = Order.objects.exclude(status='cancelled').filter(created_at__gte=timezone.now()-timedelta(days=365)).annotate(month=TruncMonth('created_at')).values('month').annotate(total=Sum('total')).order_by('month')
    chart_labels = [x['month'].strftime('%b %Y') for x in month_data]
    chart_values = [float(x['total']) for x in month_data]
    ctx = {
        'product_count': Product.objects.count(),
        'order_count': Order.objects.count(),
        'customer_count': User.objects.filter(is_staff=False).count(),
        'message_count': ContactMessage.objects.filter(is_read=False).count(),
        'total_revenue': total_revenue,
        'recent_orders': recent_orders,
        'low_stock': low_stock,
        'chart_labels': json.dumps(chart_labels),
        'chart_values': json.dumps(chart_values),
    }
    return render(request, 'dashboard/index.html', ctx)

@staff_required
def dashboard_products(request):
    products = Product.objects.select_related('category').order_by('-created_at')
    q = request.GET.get('q', '')
    if q:
        products = products.filter(Q(name__icontains=q) | Q(sku__icontains=q) | Q(brand__icontains=q))
    return render(request, 'dashboard/products.html', {'products': products, 'q': q})

@staff_required
def dashboard_product_form(request, pk=None):
    product = get_object_or_404(Product, pk=pk) if pk else None
    form = ProductForm(request.POST or None, instance=product)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Produit enregistré.')
        return redirect('dashboard_products')
    return render(request, 'dashboard/form.html', {'form': form, 'title': 'Modifier le produit' if product else 'Ajouter un produit'})

@staff_required
@require_POST
def dashboard_product_delete(request, pk):
    get_object_or_404(Product, pk=pk).delete()
    messages.success(request, 'Produit supprimé.')
    return redirect('dashboard_products')

@staff_required
def dashboard_categories(request):
    categories = Category.objects.annotate(product_count=Count('products'))
    return render(request, 'dashboard/categories.html', {'categories': categories})

@staff_required
def dashboard_category_form(request, pk=None):
    category = get_object_or_404(Category, pk=pk) if pk else None
    form = CategoryForm(request.POST or None, instance=category)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Catégorie enregistrée.')
        return redirect('dashboard_categories')
    return render(request, 'dashboard/form.html', {'form': form, 'title': 'Modifier la catégorie' if category else 'Ajouter une catégorie'})

@staff_required
@require_POST
def dashboard_category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if category.products.exists():
        messages.error(request, 'Impossible de supprimer une catégorie contenant des produits.')
    else:
        category.delete()
        messages.success(request, 'Catégorie supprimée.')
    return redirect('dashboard_categories')

@staff_required
def dashboard_orders(request):
    orders = Order.objects.select_related('user')
    status = request.GET.get('status', '')
    q = request.GET.get('q', '')
    if status:
        orders = orders.filter(status=status)
    if q:
        orders = orders.filter(Q(reference__icontains=q) | Q(full_name__icontains=q) | Q(phone__icontains=q))
    return render(request, 'dashboard/orders.html', {'orders': orders, 'status': status, 'q': q, 'statuses': Order.STATUS_CHOICES})

@staff_required
def dashboard_order_detail(request, pk):
    order = get_object_or_404(Order.objects.prefetch_related('items'), pk=pk)
    form = OrderStatusForm(request.POST or None, instance=order)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Statut de la commande mis à jour.')
        return redirect('dashboard_order_detail', pk=order.pk)
    return render(request, 'dashboard/order_detail.html', {'order': order, 'form': form})

@staff_required
def dashboard_messages(request):
    messages_list = ContactMessage.objects.all()
    return render(request, 'dashboard/messages.html', {'messages_list': messages_list})

@staff_required
def dashboard_message_detail(request, pk):
    item = get_object_or_404(ContactMessage, pk=pk)
    if not item.is_read:
        item.is_read = True
        item.save(update_fields=['is_read'])
    return render(request, 'dashboard/message_detail.html', {'item': item})

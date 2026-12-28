from django.contrib import admin
from .models import Category, ContactMessage, CustomerProfile, Order, OrderItem, Product

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active')
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'brand', 'price', 'stock', 'featured', 'is_active')
    list_filter = ('category', 'featured', 'is_active')
    search_fields = ('name', 'sku', 'brand')
    prepopulated_fields = {'slug': ('name',)}

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('reference', 'full_name', 'status', 'total', 'created_at')
    list_filter = ('status', 'payment_method')
    search_fields = ('reference', 'full_name', 'phone')
    inlines = [OrderItemInline]

admin.site.register(ContactMessage)
admin.site.register(CustomerProfile)

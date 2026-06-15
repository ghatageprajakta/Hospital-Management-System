from django.contrib import admin
from .models import Category, Book, Cart, CartItem, Order, OrderItem

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display        = ['name', 'slug', 'book_count']
    search_fields       = ['name']
    prepopulated_fields = {'slug': ('name',)}

    def book_count(self, obj):
        return obj.books.count()
    book_count.short_description = 'Total Books'


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display  = ['title', 'category', 'price', 'rating', 'in_stock']
    list_filter   = ['category', 'rating', 'in_stock']
    search_fields = ['title', 'upc']
    list_per_page = 20
    ordering      = ['title']

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display  = ['id', 'get_user', 'get_status', 'get_total', 'get_date', 'expected_delivery']
    search_fields = ['name', 'phone']
    fields        = ['user', 'status', 'name', 'phone', 'address', 'city', 'pincode', 'total', 'expected_delivery']

    def get_user(self, obj):
        return obj.user.username
    get_user.short_description = 'User'

    def get_status(self, obj):
        return obj.status
    get_status.short_description = 'Status'

    def get_total(self, obj):
        return obj.total
    get_total.short_description = 'Total'

    def get_date(self, obj):
        return obj.created_at
    get_date.short_description = 'Date'


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ['order', 'book', 'quantity', 'price']
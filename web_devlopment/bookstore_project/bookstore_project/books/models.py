from django.db import models
from django.utils.text import slugify
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.shortcuts import redirect,render
from django.contrib.auth.models import User


class Category(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


RATING_CHOICES = [
    (1, '1 Star'),
    (2, '2 Stars'),
    (3, '3 Stars'),
    (4, '4 Stars'),
    (5, '5 Stars'),
]

class Book(models.Model):
    title       = models.CharField(max_length=500)
    price       = models.DecimalField(max_digits=6, decimal_places=2)
    rating      = models.IntegerField(choices=RATING_CHOICES, default=1)
    in_stock    = models.BooleanField(default=True)
    image_url   = models.URLField(max_length=500)
    description = models.TextField(blank=True, default='')
    upc         = models.CharField(max_length=100, blank=True, default='')
    book_url    = models.URLField(max_length=500, blank=True, default='')
    category    = models.ForeignKey(
                      Category,
                      on_delete=models.CASCADE,
                      related_name='books'
                  )
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['title']

    def __str__(self):
        return self.title

    def get_stars(self):
        
        return range(self.rating)

    def get_empty_stars(self):
        return range(5 - self.rating)
    

    
class Cart(models.Model):
    user       = models.OneToOneField(User, on_delete=models.CASCADE, related_name='cart')
    created_at = models.DateTimeField(auto_now_add=True)
 
    def __str__(self):
        return f"{self.user.username}'s Cart"
 
    def get_total(self):
        # Cart madhe saglya items cha total price
        return sum(item.get_subtotal() for item in self.items.all())
 
    def get_total_items(self):
        # Cart madhe kitya books aahet
        return sum(item.quantity for item in self.items.all())
 
 

# CartItem Model — Cart + Book + Quantity

class CartItem(models.Model):
    cart     = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    book     = models.ForeignKey(Book, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
 
    def __str__(self):
        return f"{self.quantity} x {self.book.title}"
 
    def get_subtotal(self):
        
        return self.book.price * self.quantity
    
class Profile(models.Model):
    user       = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    photo      = models.ImageField(upload_to='profiles/', blank=True, null=True)
    bio        = models.TextField(blank=True, default='')
    phone      = models.CharField(max_length=20, blank=True, default='')

    def __str__(self):
        return f"{self.user.username}'s Profile"

    def get_photo_url(self):
        if self.photo:
            return self.photo.url
        return None
    
# ─────────────────────────────────────────────────────────────────────────────
# Order Model
# ─────────────────────────────────────────────────────────────────────────────
ORDER_STATUS = [
    ('pending',    'Pending'),
    ('confirmed',  'Confirmed'),
    ('shipped',    'Shipped'),
    ('delivered',  'Delivered'),
    ('cancelled',  'Cancelled'),
]

class Order(models.Model):
    user       = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    status     = models.CharField(max_length=20, choices=ORDER_STATUS, default='pending')
    total      = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    name       = models.CharField(max_length=200)
    phone      = models.CharField(max_length=20)
    address    = models.TextField()
    city       = models.CharField(max_length=100)
    pincode    = models.CharField(max_length=10)
    created_at = models.DateTimeField(auto_now_add=True)
    expected_delivery = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"Order #{self.pk} — {self.user.username}"


# ─────────────────────────────────────────────────────────────────────────────
# OrderItem Model
# ─────────────────────────────────────────────────────────────────────────────
class OrderItem(models.Model):
    order    = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    book     = models.ForeignKey(Book, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price    = models.DecimalField(max_digits=6, decimal_places=2)

    def __str__(self):
        return f"{self.quantity} x {self.book.title}"

    def get_subtotal(self):
        return self.price * self.quantity
    

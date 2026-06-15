from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from .models import Book, Category
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django import forms
from .models import Book, Category, Cart, CartItem, Profile, Order, OrderItem
from django.http import JsonResponse
from datetime import timedelta
from django.utils import timezone



def home_view(request):
    categories = Category.objects.all()
    books_list = Book.objects.all()

    paginator   = Paginator(books_list, 20)
    page_number = request.GET.get('page', 1)
    page_obj    = paginator.get_page(page_number)

    context = {
        'categories': categories,
        'page_obj'  : page_obj,     
    }
    return render(request, 'home.html', context)

def category_view(request, slug):
    category   = get_object_or_404(Category, slug=slug)
    categories = Category.objects.all()    
    books      = category.books.all()

   
    sort = request.GET.get('sort', '')    
    if sort == 'price_low':
        books = books.order_by('price')
    elif sort == 'price_high':
        books = books.order_by('-price')
    elif sort == 'rating':
        books = books.order_by('-rating')
    elif sort == 'title':
        books = books.order_by('title')

    
    paginator   = Paginator(books, 20)
    page_number = request.GET.get('page', 1)
    page_obj    = paginator.get_page(page_number)

    context = {
        'category'  : category,
        'categories': categories,
        'page_obj'  : page_obj,
        'sort'      : sort,
    }
    return render(request, 'category.html', context)



def book_detail_view(request, pk):
    book       = get_object_or_404(Book, pk=pk)
    categories = Category.objects.all()    

   
    related_books = Book.objects.filter(
        category=book.category
    ).exclude(pk=pk)[:4]

    context = {
        'book'         : book,
        'categories'   : categories,
        'related_books': related_books,
    }
    return render(request, 'book_detail.html', context)
def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()
    categories = Category.objects.all()
    return render(request, 'signup.html', {'form': form, 'categories': categories})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = AuthenticationForm()
    categories = Category.objects.all()
    return render(request, 'login.html', {'form': form, 'categories': categories})

def logout_view(request):
    logout(request)
    return redirect('login')


# Cart View
@login_required(login_url='login')
def cart_view(request):
    categories = Category.objects.all()
    cart, _    = Cart.objects.get_or_create(user=request.user)
    items      = cart.items.select_related('book').all()
    return render(request, 'cart.html', {
        'categories': categories,
        'cart'      : cart,
        'items'     : items,
    })


# Add to Cart
@login_required(login_url='login')
def add_to_cart(request, pk):
    book          = get_object_or_404(Book, pk=pk)
    cart, _       = Cart.objects.get_or_create(user=request.user)
    item, created = CartItem.objects.get_or_create(cart=cart, book=book)

    if not created:
        item.quantity += 1
        item.save()

    return redirect('cart')


# Remove from Cart
@login_required(login_url='login')
def remove_from_cart(request, pk):
    cart       = get_object_or_404(Cart, user=request.user)
    item       = get_object_or_404(CartItem, cart=cart, book__pk=pk)
    book_title = item.book.title
    item.delete()
    messages.info(request, f'"{book_title}" cart madhuun kadhla.')
    return redirect('cart')

# Update Quantity
@login_required(login_url='login')
def update_quantity(request, pk):
    cart     = get_object_or_404(Cart, user=request.user)
    item     = get_object_or_404(CartItem, cart=cart, book__pk=pk)
    quantity = int(request.POST.get('quantity', 1))

    if quantity < 1:
        item.delete()
        messages.info(request, 'Item cart madhuun kadhla.')
    else:
        item.quantity = quantity
        item.save()
        messages.success(request, 'Quantity updated!')

    return redirect('cart')


# Profile Form
class ProfileForm(forms.ModelForm):
    first_name = forms.CharField(max_length=100, required=False,
        widget=forms.TextInput(attrs={
            'style': 'width:100%;padding:12px 16px;border:2px solid #ede9fe;border-radius:12px;font-size:0.9rem;outline:none;',
            'placeholder': 'First name'
        }))
    last_name = forms.CharField(max_length=100, required=False,
        widget=forms.TextInput(attrs={
            'style': 'width:100%;padding:12px 16px;border:2px solid #ede9fe;border-radius:12px;font-size:0.9rem;outline:none;',
            'placeholder': 'Last name'
        }))
    email = forms.EmailField(required=False,
        widget=forms.EmailInput(attrs={
            'style': 'width:100%;padding:12px 16px;border:2px solid #ede9fe;border-radius:12px;font-size:0.9rem;outline:none;',
            'placeholder': 'Email address'
        }))

    class Meta:
        model  = Profile
        fields = ['photo', 'bio', 'phone']
        widgets = {
            'bio': forms.Textarea(attrs={
                'rows': 3,
                'style': 'width:100%;padding:12px 16px;border:2px solid #ede9fe;border-radius:12px;font-size:0.9rem;outline:none;resize:none;',
                'placeholder': 'Tell something about yourself...'
            }),
            'phone': forms.TextInput(attrs={
                'style': 'width:100%;padding:12px 16px;border:2px solid #ede9fe;border-radius:12px;font-size:0.9rem;outline:none;',
                'placeholder': 'Phone number'
            }),
            'photo': forms.FileInput(attrs={
                'style': 'width:100%;padding:8px;border:2px dashed #ede9fe;border-radius:12px;font-size:0.9rem;',
                'accept': 'image/*'
            }),
        }



# Profile View
@login_required(login_url='login')
def profile_view(request):
    categories = Category.objects.all()
    profile, _ = Profile.objects.get_or_create(user=request.user)
    cart, _    = Cart.objects.get_or_create(user=request.user)

    # ── Profile completion calculate karo ──
    completion = 0
    if request.user.first_name:  completion += 20
    if request.user.email:       completion += 20
    if profile.photo:            completion += 20
    if profile.phone:            completion += 20
    if profile.bio:              completion += 20

    return render(request, 'profile.html', {
        'categories': categories,
        'profile'   : profile,
        'cart'      : cart,
        'completion': completion,
    })

# Edit Profile View
@login_required(login_url='login')
def edit_profile_view(request):
    categories = Category.objects.all()
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            
            if 'photo-clear' in request.POST:
                if profile.photo:
                    profile.photo.delete(save=False) 
                    profile.photo = None             

            request.user.first_name = form.cleaned_data.get('first_name', '')
            request.user.last_name  = form.cleaned_data.get('last_name', '')
            request.user.email      = form.cleaned_data.get('email', '')
            request.user.save()
            
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    else:
        form = ProfileForm(instance=profile, initial={
            'first_name': request.user.first_name,
            'last_name' : request.user.last_name,
            'email'     : request.user.email,
        })

    return render(request, 'edit_profile.html', {
        'categories': categories,
        'form'      : form,
        'profile'   : profile,
    })


@login_required(login_url='login')
def delete_photo(request):
    if request.method == 'POST':
        profile = get_object_or_404(Profile, user=request.user)
        if profile.photo:
            profile.photo.delete(save=False)
            profile.photo = None
            profile.save()
            messages.success(request, 'Photo deleted!')
    return redirect('edit_profile')



def search_view(request):
    categories = Category.objects.all()
    query      = request.GET.get('q', '')
    ajax       = request.GET.get('ajax', '')
    books      = []

    if query:
        books = Book.objects.filter(title__icontains=query)[:8]

    if ajax:
        data = [{
            'id'       : b.pk,
            'title'    : b.title,
            'price'    : str(b.price),
            'image_url': b.image_url,
        } for b in books]
        return JsonResponse({'books': data})

    return render(request, 'search.html', {
        'categories': categories,
        'books'     : books,
        'query'     : query,
    })

# Checkout View — Address form
@login_required(login_url='login')
def checkout_view(request):
    categories = Category.objects.all()
    cart, _    = Cart.objects.get_or_create(user=request.user)
    items      = cart.items.select_related('book').all()


    if not items:
        return redirect('cart')

    if request.method == 'POST':
        name    = request.POST.get('name')
        phone   = request.POST.get('phone')
        address = request.POST.get('address')
        city    = request.POST.get('city')
        pincode = request.POST.get('pincode')

        # Order create करा
        order = Order.objects.create(
            user    = request.user,
            name    = name,
            phone   = phone,
            address = address,
            city    = city,
            pincode = pincode,
            total   = cart.get_total(),
            status  = 'confirmed',
            expected_delivery = timezone.now().date() + timedelta(days=5),
           
        )

        # Cart items → OrderItems मध्ये copy करा
        for item in items:
            OrderItem.objects.create(
                order    = order,
                book     = item.book,
                quantity = item.quantity,
                price    = item.book.price,
            )

      
        cart.items.all().delete()

        return redirect('order_confirm', pk=order.pk)

    return render(request, 'checkout.html', {
        'categories': categories,
        'cart'      : cart,
        'items'     : items,
    })


# Order Confirm View — Thank you page
@login_required(login_url='login')
def order_confirm_view(request, pk):
    categories = Category.objects.all()
    order      = get_object_or_404(Order, pk=pk, user=request.user)
    return render(request, 'order_confirm.html', {
        'categories': categories,
        'order'     : order,
    })


# Order Detail View — Invoice
@login_required(login_url='login')
def order_detail_view(request, pk):
    categories = Category.objects.all()
    order      = get_object_or_404(Order, pk=pk, user=request.user)
    return render(request, 'order_detail.html', {
        'categories': categories,
        'order'     : order,
    })


# My Orders View — सगळे orders list

@login_required(login_url='login')
def my_orders_view(request):
    categories = Category.objects.all()
    orders     = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'my_orders.html', {
        'categories': categories,
        'orders'    : orders,
    })


@login_required(login_url='login')
def buy_now(request, pk):
    book = get_object_or_404(Book, pk=pk)

    cart, _ = Cart.objects.get_or_create(user=request.user)
    cart.items.all().delete()

    CartItem.objects.create(cart=cart, book=book, quantity=1)

    return redirect('checkout')

@login_required(login_url='login')
def order_tracking_view(request, pk):
    categories = Category.objects.all()
    order      = get_object_or_404(Order, pk=pk, user=request.user)
    return render(request, 'order_tracking.html', {
        'categories': categories,
        'order'     : order,
    })


@login_required(login_url='login')
def cancel_order(request, pk):
    if request.method == 'POST':          # ← हे आहे का?
        order = get_object_or_404(Order, pk=pk, user=request.user)
        if order.status == 'confirmed':
            order.status = 'cancelled'
            order.save()
            messages.success(request, f'Order #{order.pk} cancelled!')
        else:
            messages.error(request, 'This order cannot be cancelled.')
    return redirect('order_tracking', pk=pk)




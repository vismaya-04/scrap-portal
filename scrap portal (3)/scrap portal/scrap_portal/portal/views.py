from django.shortcuts import render, redirect
from .models import Product, Category, Cart, CartItem
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.shortcuts import get_object_or_404
from django.db.models import Q
from .forms import ProductForm, ProductImageFormSet

def home(request):
    query = request.GET.get('q', '')
    categories = Category.objects.all()
    if query:
        products = Product.objects.filter(
            Q(name__icontains=query) | 
            Q(description__icontains=query) | 
            Q(category__name__icontains=query),
            is_sold=False
        )
        return render(request, 'portal/home.html', {'products': products, 'query': query})
    else:
        categorized_products = {category.name: Product.objects.filter(category=category, is_sold=False)[:6] for category in categories}
        return render(request, 'portal/home.html', {'categorized_products': categorized_products})

@login_required
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST)
        formset = ProductImageFormSet(request.POST, request.FILES)
        if form.is_valid() and formset.is_valid():
            product = form.save(commit=False)
            product.seller = request.user
            product.phone_number = form.cleaned_data['phone_number'] 
            product.save()
            formset.instance = product
            formset.save()
            messages.success(request, 'Product added successfully!')
            return redirect('home')
    else:
        form = ProductForm()
        formset = ProductImageFormSet()
    return render(request, 'portal/add_product.html', {'form': form, 'formset': formset})

def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    return render(request, 'portal/product_detail.html', {'product': product})

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}! You can now log in.')
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'portal/register.html', {'form': form})

@login_required
def add_to_cart(request, product_id):
    cart, created = Cart.objects.get_or_create(user=request.user)
    product = get_object_or_404(Product, id=product_id)
    cart_item, item_created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not item_created:
        cart_item.quantity += 1
        cart_item.save()
    messages.success(request, 'Product added to cart!')
    return redirect('view_cart')

@login_required
def view_cart(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    total = sum(item.product.price * item.quantity for item in cart.items.all())
    for item in cart.items.all():
        item.item_total = item.product.price * item.quantity
    return render(request, 'portal/cart.html', {'cart': cart, 'total': total})

@login_required
def remove_from_cart(request, item_id):
    cart = get_object_or_404(Cart, user=request.user)
    cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)
    cart_item.delete()
    messages.success(request, 'Item removed from cart!')
    return redirect('view_cart')

@login_required
def checkout(request):
    cart = get_object_or_404(Cart, user=request.user)
    if request.method == 'POST':
        for item in cart.items.all():
            product = item.product
            if product.quantity >= item.quantity:
                product.quantity -= item.quantity
                product.is_sold = (product.quantity == 0)
                product.save()
            else:
                messages.error(request, f'Not enough stock for {product.name}.')
                return redirect('view_cart')
        cart.items.all().delete()
        messages.success(request, 'Purchase completed successfully!')
        return redirect('home')
    return render(request, 'portal/checkout.html', {'cart': cart})


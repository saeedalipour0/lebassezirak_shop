from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Cart, CartItem
from products.models import Product

@login_required
def cart_detail(request):
    """نمایش سبد خرید"""
    cart, created = Cart.objects.get_or_create(user=request.user)
    return render(request, 'cart/cart_detail.html', {'cart': cart})

@login_required
def add_to_cart(request, product_id):
    """افزودن محصول به سبد خرید"""
    product = get_object_or_404(Product, id=product_id, is_active=True)
    cart, created = Cart.objects.get_or_create(user=request.user)
    
    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={'quantity': 1}
    )
    
    if not created:
        if cart_item.increase_quantity():
            messages.success(request, f'تعداد {product.name} در سبد خرید افزایش یافت')
        else:
            messages.error(request, f'موجودی کافی برای {product.name} وجود ندارد')
    else:
        messages.success(request, f'{product.name} به سبد خرید اضافه شد')
    
    return redirect('cart:cart_detail')

@login_required
def remove_from_cart(request, item_id):
    """حذف محصول از سبد خرید"""
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    product_name = cart_item.product.name
    cart_item.delete()
    messages.success(request, f'{product_name} از سبد خرید حذف شد')
    return redirect('cart:cart_detail')

@login_required
def update_cart_item(request, item_id):
    """بروزرسانی تعداد محصول در سبد خرید"""
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
        
        if quantity <= 0:
            cart_item.delete()
            messages.success(request, 'محصول از سبد خرید حذف شد')
        else:
            if cart_item.product.can_add_to_cart(quantity):
                cart_item.quantity = quantity
                cart_item.save()
                messages.success(request, 'تعداد محصول بروزرسانی شد')
            else:
                messages.error(request, 'موجودی کافی نیست')
    
    return redirect('cart:cart_detail')
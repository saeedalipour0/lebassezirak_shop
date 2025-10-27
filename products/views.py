from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q, Count, Avg
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import Product, Category, Brand, ProductReview

def home(request):
    """صفحه اصلی"""
    featured_products = Product.objects.filter(
        is_active=True, 
        is_featured=True
    ).select_related('category', 'brand')[:8]
    
    new_products = Product.objects.filter(
        is_active=True, 
        is_new=True
    ).select_related('category', 'brand')[:8]
    
    # محصولات پرفروش
    bestseller_products = Product.objects.filter(
        is_active=True,
        is_bestseller=True
    ).select_related('category', 'brand')[:8]
    
    # دسته‌بندی‌های اصلی (بدون والد) - برای نمایش در ناوبری
    main_categories = Category.objects.filter(
        is_active=True,
        parent__isnull=True  # فقط دسته‌بندی‌های اصلی
    ).annotate(
        product_count=Count('products')
    ).filter(
        product_count__gt=0
    ).order_by('display_order', 'name')
    
    # دسته‌بندی‌های محبوب (دارای بیشترین محصول)
    popular_categories = Category.objects.filter(
        is_active=True,
        parent__isnull=True
    ).annotate(
        product_count=Count('products')
    ).filter(
        product_count__gt=0
    ).order_by('-product_count')[:6]
    
    # برندهای محبوب
    popular_brands = Brand.objects.filter(
        is_active=True
    ).annotate(
        product_count=Count('products')
    ).filter(
        product_count__gt=0
    ).order_by('-product_count')[:6]
    
    # محصولات دارای تخفیف ویژه
    discounted_products = Product.objects.filter(
        is_active=True,
        discount_percentage__gt=0
    ).select_related('category', 'brand')[:6]
    
    context = {
        'featured_products': featured_products,
        'new_products': new_products,
        'bestseller_products': bestseller_products,
        'main_categories': main_categories,  # اضافه کردن دسته‌بندی‌های اصلی برای ناوبری
        'popular_categories': popular_categories,
        'popular_brands': popular_brands,
        'discounted_products': discounted_products,
    }
    return render(request, 'products/home.html', context)

def product_list(request):
    """لیست تمام محصولات با فیلتر و صفحه‌بندی"""
    products = Product.objects.filter(is_active=True).select_related('category', 'brand')
    
    # فیلترها
    category_slug = request.GET.get('category')
    brand_slug = request.GET.get('brand')
    product_type = request.GET.get('type')
    size = request.GET.get('size')
    color = request.GET.get('color')
    gender = request.GET.get('gender')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    has_discount = request.GET.get('has_discount')
    in_stock = request.GET.get('in_stock')
    
    # اعمال فیلترها
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug, is_active=True)
        # دریافت محصولات این دسته و زیردسته‌ها
        all_categories = [category] + category.get_all_children()
        products = products.filter(category__in=all_categories)
    
    if brand_slug:
        brand = get_object_or_404(Brand, slug=brand_slug, is_active=True)
        products = products.filter(brand=brand)
    
    if product_type:
        products = products.filter(product_type=product_type)
    
    if size:
        products = products.filter(
            Q(size=size) | Q(variants__size=size)
        ).distinct()
    
    if color:
        products = products.filter(
            Q(color=color) | Q(variants__color=color)
        ).distinct()
    
    if gender:
        products = products.filter(category__gender=gender)
    
    # فیلتر قیمت
    if min_price:
        try:
            products = products.filter(price__gte=float(min_price))
        except (ValueError, TypeError):
            pass
    
    if max_price:
        try:
            products = products.filter(price__lte=float(max_price))
        except (ValueError, TypeError):
            pass
    
    # فیلتر تخفیف
    if has_discount == 'true':
        products = products.filter(discount_percentage__gt=0)
    
    # فیلتر موجودی
    if in_stock == 'true':
        products = products.filter(stock_quantity__gt=0)
    
    # مرتب‌سازی
    sort = request.GET.get('sort', 'newest')
    if sort == 'price_low':
        products = products.order_by('price')
    elif sort == 'price_high':
        products = products.order_by('-price')
    elif sort == 'popular':
        products = products.order_by('-purchase_count', '-view_count')
    elif sort == 'most_viewed':
        products = products.order_by('-view_count')
    elif sort == 'bestseller':
        products = products.order_by('-purchase_count')
    elif sort == 'discount':
        products = products.order_by('-discount_percentage')
    else:  # newest
        products = products.order_by('-created_at')
    
    # صفحه‌بندی
    paginator = Paginator(products, 12)  # 12 محصول در هر صفحه
    page = request.GET.get('page')
    
    try:
        products_page = paginator.page(page)
    except PageNotAnInteger:
        products_page = paginator.page(1)
    except EmptyPage:
        products_page = paginator.page(paginator.num_pages)
    
    # داده‌های فیلتر - اضافه کردن دسته‌بندی‌های اصلی برای ناوبری
    main_categories = Category.objects.filter(
        is_active=True,
        parent__isnull=True
    ).annotate(
        product_count=Count('products')
    ).filter(product_count__gt=0).order_by('display_order', 'name')
    
    categories = Category.objects.filter(
        is_active=True,
        parent__isnull=True
    ).annotate(
        product_count=Count('products')
    ).filter(product_count__gt=0)
    
    brands = Brand.objects.filter(is_active=True).annotate(
        product_count=Count('products')
    ).filter(product_count__gt=0)
    
    # رنگ‌های موجود
    available_colors = Product.objects.filter(
        is_active=True
    ).values_list('color', flat=True).distinct()
    
    # سایزهای موجود
    available_sizes = Product.objects.filter(
        is_active=True,
        size__isnull=False
    ).values_list('size', flat=True).distinct()
    
    # سایزهای سوتین موجود
    available_bra_sizes = Product.objects.filter(
        is_active=True,
        bra_size__isnull=False
    ).values_list('bra_size', flat=True).distinct()
    
    context = {
        'products': products_page,
        'main_categories': main_categories,  # برای ناوبری
        'categories': categories,
        'brands': brands,
        'available_colors': available_colors,
        'available_sizes': available_sizes,
        'available_bra_sizes': available_bra_sizes,
        'product_types': dict(Product.PRODUCT_TYPE_CHOICES),
        'gender_choices': dict(Category.GENDER_CHOICES),
        'current_filters': {
            'category': category_slug,
            'brand': brand_slug,
            'type': product_type,
            'size': size,
            'color': color,
            'gender': gender,
            'min_price': min_price,
            'max_price': max_price,
            'has_discount': has_discount,
            'in_stock': in_stock,
            'sort': sort,
        }
    }
    return render(request, 'products/product_list.html', context)

def product_detail(request, slug):
    """صفحه جزئیات محصول"""
    product = get_object_or_404(
        Product.objects.select_related('category', 'brand')
                       .prefetch_related('images', 'variants', 'reviews'),
        slug=slug, 
        is_active=True
    )
    
    # افزایش تعداد بازدید
    product.view_count += 1
    product.save(update_fields=['view_count'])
    
    # محصولات مرتبط (همان دسته‌بندی)
    related_products = Product.objects.filter(
        category=product.category,
        is_active=True
    ).exclude(id=product.id).select_related('category', 'brand')[:4]
    
    # محصولات مشابه (همان برند)
    similar_products = Product.objects.filter(
        brand=product.brand,
        is_active=True
    ).exclude(id=product.id).select_related('category', 'brand')[:4]
    
    # محصولات با تخفیف مشابه
    discounted_products = Product.objects.filter(
        discount_percentage__gt=0,
        is_active=True
    ).exclude(id=product.id).select_related('category', 'brand')[:4]
    
    # بررسی موجودی وردیانت‌ها
    variants_in_stock = product.variants.filter(is_active=True, stock_quantity__gt=0)
    
    # محاسبه میانگین امتیاز محصول
    avg_rating = product.reviews.filter(is_approved=True).aggregate(
        avg_rating=Avg('rating')
    )['avg_rating'] or 0
    
    # تعداد نظرات تایید شده
    reviews_count = product.reviews.filter(is_approved=True).count()
    
    # دسته‌بندی‌های اصلی برای ناوبری
    main_categories = Category.objects.filter(
        is_active=True,
        parent__isnull=True
    ).annotate(
        product_count=Count('products')
    ).filter(product_count__gt=0).order_by('display_order', 'name')
    
    context = {
        'product': product,
        'related_products': related_products,
        'similar_products': similar_products,
        'discounted_products': discounted_products,
        'variants_in_stock': variants_in_stock,
        'reviews': product.reviews.filter(is_approved=True).order_by('-created_at')[:10],
        'avg_rating': round(avg_rating, 1),
        'reviews_count': reviews_count,
        'main_categories': main_categories,  # اضافه کردن دسته‌بندی‌ها برای ناوبری
    }
    return render(request, 'products/product_detail.html', context)

def category_detail(request, slug):
    """صفحه دسته‌بندی"""
    category = get_object_or_404(
        Category.objects.prefetch_related('children'),
        slug=slug, 
        is_active=True
    )
    
    # دریافت تمام محصولات این دسته و زیردسته‌ها
    all_categories = [category] + category.get_all_children()
    products = Product.objects.filter(
        category__in=all_categories,
        is_active=True
    ).select_related('category', 'brand')
    
    # فیلترهای اضافی
    brand_slug = request.GET.get('brand')
    product_type = request.GET.get('type')
    size = request.GET.get('size')
    color = request.GET.get('color')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    has_discount = request.GET.get('has_discount')
    sort = request.GET.get('sort', 'newest')
    
    if brand_slug:
        products = products.filter(brand__slug=brand_slug)
    
    if product_type:
        products = products.filter(product_type=product_type)
    
    if size:
        products = products.filter(
            Q(size=size) | Q(variants__size=size)
        ).distinct()
    
    if color:
        products = products.filter(
            Q(color=color) | Q(variants__color=color)
        ).distinct()
    
    # فیلتر قیمت
    if min_price:
        try:
            products = products.filter(price__gte=float(min_price))
        except (ValueError, TypeError):
            pass
    
    if max_price:
        try:
            products = products.filter(price__lte=float(max_price))
        except (ValueError, TypeError):
            pass
    
    # فیلتر تخفیف
    if has_discount == 'true':
        products = products.filter(discount_percentage__gt=0)
    
    # مرتب‌سازی
    if sort == 'price_low':
        products = products.order_by('price')
    elif sort == 'price_high':
        products = products.order_by('-price')
    elif sort == 'popular':
        products = products.order_by('-purchase_count')
    elif sort == 'discount':
        products = products.order_by('-discount_percentage')
    else:
        products = products.order_by('-created_at')
    
    # صفحه‌بندی
    paginator = Paginator(products, 12)
    page = request.GET.get('page')
    
    try:
        products_page = paginator.page(page)
    except PageNotAnInteger:
        products_page = paginator.page(1)
    except EmptyPage:
        products_page = paginator.page(paginator.num_pages)
    
    # برندهای موجود در این دسته‌بندی
    available_brands = Brand.objects.filter(
        products__category__in=all_categories,
        products__is_active=True
    ).distinct().annotate(
        product_count=Count('products')
    ).order_by('-product_count')
    
    # زیردسته‌بندی‌ها
    subcategories = category.children.filter(is_active=True).annotate(
        product_count=Count('products')
    ).filter(product_count__gt=0)
    
    # دسته‌بندی‌های اصلی برای ناوبری
    main_categories = Category.objects.filter(
        is_active=True,
        parent__isnull=True
    ).annotate(
        product_count=Count('products')
    ).filter(product_count__gt=0).order_by('display_order', 'name')
    
    context = {
        'category': category,
        'products': products_page,
        'available_brands': available_brands,
        'subcategories': subcategories,
        'main_categories': main_categories,  # اضافه کردن دسته‌بندی‌های اصلی
        'product_types': dict(Product.PRODUCT_TYPE_CHOICES),
        'current_filters': {
            'brand': brand_slug,
            'type': product_type,
            'size': size,
            'color': color,
            'min_price': min_price,
            'max_price': max_price,
            'has_discount': has_discount,
            'sort': sort,
        }
    }
    return render(request, 'products/category_detail.html', context)

def brand_detail(request, slug):
    """صفحه برند"""
    brand = get_object_or_404(Brand, slug=slug, is_active=True)
    
    products = Product.objects.filter(
        brand=brand, 
        is_active=True
    ).select_related('category', 'brand')
    
    # فیلترهای اضافی
    category_slug = request.GET.get('category')
    product_type = request.GET.get('type')
    size = request.GET.get('size')
    color = request.GET.get('color')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    has_discount = request.GET.get('has_discount')
    sort = request.GET.get('sort', 'newest')
    
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug, is_active=True)
        products = products.filter(category=category)
    
    if product_type:
        products = products.filter(product_type=product_type)
    
    if size:
        products = products.filter(
            Q(size=size) | Q(variants__size=size)
        ).distinct()
    
    if color:
        products = products.filter(
            Q(color=color) | Q(variants__color=color)
        ).distinct()
    
    # فیلتر قیمت
    if min_price:
        try:
            products = products.filter(price__gte=float(min_price))
        except (ValueError, TypeError):
            pass
    
    if max_price:
        try:
            products = products.filter(price__lte=float(max_price))
        except (ValueError, TypeError):
            pass
    
    # فیلتر تخفیف
    if has_discount == 'true':
        products = products.filter(discount_percentage__gt=0)
    
    # مرتب‌سازی
    if sort == 'price_low':
        products = products.order_by('price')
    elif sort == 'price_high':
        products = products.order_by('-price')
    elif sort == 'popular':
        products = products.order_by('-purchase_count')
    elif sort == 'discount':
        products = products.order_by('-discount_percentage')
    else:
        products = products.order_by('-created_at')
    
    # صفحه‌بندی
    paginator = Paginator(products, 12)
    page = request.GET.get('page')
    
    try:
        products_page = paginator.page(page)
    except PageNotAnInteger:
        products_page = paginator.page(1)
    except EmptyPage:
        products_page = paginator.page(paginator.num_pages)
    
    # دسته‌بندی‌های موجود برای این برند
    available_categories = Category.objects.filter(
        products__brand=brand,
        products__is_active=True
    ).distinct().annotate(
        product_count=Count('products')
    ).order_by('-product_count')
    
    # دسته‌بندی‌های اصلی برای ناوبری
    main_categories = Category.objects.filter(
        is_active=True,
        parent__isnull=True
    ).annotate(
        product_count=Count('products')
    ).filter(product_count__gt=0).order_by('display_order', 'name')
    
    context = {
        'brand': brand,
        'products': products_page,
        'available_categories': available_categories,
        'main_categories': main_categories,  # اضافه کردن دسته‌بندی‌های اصلی
        'product_types': dict(Product.PRODUCT_TYPE_CHOICES),
        'current_filters': {
            'category': category_slug,
            'type': product_type,
            'size': size,
            'color': color,
            'min_price': min_price,
            'max_price': max_price,
            'has_discount': has_discount,
            'sort': sort,
        }
    }
    return render(request, 'products/brand_detail.html', context)

def search_products(request):
    """جستجوی محصولات"""
    query = request.GET.get('q', '').strip()
    
    if not query:
        messages.info(request, 'لطفاً عبارت جستجو را وارد کنید.')
        return redirect('products:product_list')
    
    # جستجو در نام، توضیحات و برند محصولات
    products = Product.objects.filter(
        Q(name__icontains=query) |
        Q(description__icontains=query) |
        Q(short_description__icontains=query) |
        Q(brand__name__icontains=query) |
        Q(category__name__icontains=query),
        is_active=True
    ).select_related('category', 'brand').distinct()
    
    # مرتب‌سازی
    sort = request.GET.get('sort', 'relevance')
    if sort == 'price_low':
        products = products.order_by('price')
    elif sort == 'price_high':
        products = products.order_by('-price')
    elif sort == 'newest':
        products = products.order_by('-created_at')
    elif sort == 'popular':
        products = products.order_by('-purchase_count')
    else:  # relevance
        products = products.order_by('-purchase_count', '-view_count')
    
    # صفحه‌بندی
    paginator = Paginator(products, 12)
    page = request.GET.get('page')
    
    try:
        products_page = paginator.page(page)
    except PageNotAnInteger:
        products_page = paginator.page(1)
    except EmptyPage:
        products_page = paginator.page(paginator.num_pages)
    
    # دسته‌بندی‌های اصلی برای ناوبری
    main_categories = Category.objects.filter(
        is_active=True,
        parent__isnull=True
    ).annotate(
        product_count=Count('products')
    ).filter(product_count__gt=0).order_by('display_order', 'name')
    
    context = {
        'products': products_page,
        'query': query,
        'results_count': products.count(),
        'current_sort': sort,
        'main_categories': main_categories,  # اضافه کردن دسته‌بندی‌ها برای ناوبری
    }
    return render(request, 'products/search_results.html', context)

@login_required
def add_to_wishlist(request, product_id):
    """افزودن محصول به لیست علاقه‌مندی‌ها"""
    product = get_object_or_404(Product, id=product_id, is_active=True)
    
    # اینجا می‌توانید مدل Wishlist را اضافه کنید
    # فعلاً فقط پیام نمایش می‌دهیم
    messages.success(request, f'"{product.name}" به علاقه‌مندی‌ها اضافه شد')
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': True, 'message': 'محصول به علاقه‌مندی‌ها اضافه شد'})
    
    return redirect('products:product_detail', slug=product.slug)

def special_offers(request):
    """صفحه محصولات دارای تخفیف"""
    products = Product.objects.filter(
        is_active=True,
        discount_percentage__gt=0
    ).select_related('category', 'brand')
    
    # فیلترهای اضافی
    category_slug = request.GET.get('category')
    brand_slug = request.GET.get('brand')
    min_discount = request.GET.get('min_discount')
    
    if category_slug:
        products = products.filter(category__slug=category_slug)
    
    if brand_slug:
        products = products.filter(brand__slug=brand_slug)
    
    if min_discount:
        try:
            products = products.filter(discount_percentage__gte=int(min_discount))
        except (ValueError, TypeError):
            pass
    
    # مرتب‌سازی
    sort = request.GET.get('sort', 'discount')
    if sort == 'price_low':
        products = products.order_by('price')
    elif sort == 'price_high':
        products = products.order_by('-price')
    elif sort == 'newest':
        products = products.order_by('-created_at')
    elif sort == 'popular':
        products = products.order_by('-purchase_count')
    else:  # discount
        products = products.order_by('-discount_percentage')
    
    # صفحه‌بندی
    paginator = Paginator(products, 12)
    page = request.GET.get('page')
    
    try:
        products_page = paginator.page(page)
    except PageNotAnInteger:
        products_page = paginator.page(1)
    except EmptyPage:
        products_page = paginator.page(paginator.num_pages)
    
    # دسته‌بندی‌های اصلی برای ناوبری
    main_categories = Category.objects.filter(
        is_active=True,
        parent__isnull=True
    ).annotate(
        product_count=Count('products')
    ).filter(product_count__gt=0).order_by('display_order', 'name')
    
    context = {
        'products': products_page,
        'title': 'تخفیف‌های ویژه',
        'current_sort': sort,
        'main_categories': main_categories,  # اضافه کردن دسته‌بندی‌ها
        'current_filters': {
            'category': category_slug,
            'brand': brand_slug,
            'min_discount': min_discount,
        }
    }
    return render(request, 'products/special_offers.html', context)

def new_arrivals(request):
    """صفحه محصولات جدید"""
    products = Product.objects.filter(
        is_active=True,
        is_new=True
    ).select_related('category', 'brand')
    
    # فیلترهای اضافی
    category_slug = request.GET.get('category')
    brand_slug = request.GET.get('brand')
    
    if category_slug:
        products = products.filter(category__slug=category_slug)
    
    if brand_slug:
        products = products.filter(brand__slug=brand_slug)
    
    # مرتب‌سازی
    sort = request.GET.get('sort', 'newest')
    if sort == 'price_low':
        products = products.order_by('price')
    elif sort == 'price_high':
        products = products.order_by('-price')
    elif sort == 'popular':
        products = products.order_by('-purchase_count')
    else:  # newest
        products = products.order_by('-created_at')
    
    # صفحه‌بندی
    paginator = Paginator(products, 12)
    page = request.GET.get('page')
    
    try:
        products_page = paginator.page(page)
    except PageNotAnInteger:
        products_page = paginator.page(1)
    except EmptyPage:
        products_page = paginator.page(paginator.num_pages)
    
    # دسته‌بندی‌های اصلی برای ناوبری
    main_categories = Category.objects.filter(
        is_active=True,
        parent__isnull=True
    ).annotate(
        product_count=Count('products')
    ).filter(product_count__gt=0).order_by('display_order', 'name')
    
    context = {
        'products': products_page,
        'title': 'محصولات جدید',
        'current_sort': sort,
        'main_categories': main_categories,  # اضافه کردن دسته‌بندی‌ها
        'current_filters': {
            'category': category_slug,
            'brand': brand_slug,
        }
    }
    return render(request, 'products/new_arrivals.html', context)

@login_required
def add_review(request, product_id):
    """افزودن نظر برای محصول"""
    if request.method == 'POST':
        product = get_object_or_404(Product, id=product_id, is_active=True)
        rating = request.POST.get('rating')
        title = request.POST.get('title')
        comment = request.POST.get('comment')
        
        # بررسی اینکه کاربر قبلاً نظر داده یا نه
        existing_review = ProductReview.objects.filter(
            product=product, 
            user=request.user
        ).first()
        
        if existing_review:
            messages.warning(request, 'شما قبلاً برای این محصول نظر داده‌اید.')
        elif rating and title and comment:
            ProductReview.objects.create(
                product=product,
                user=request.user,
                rating=int(rating),
                title=title,
                comment=comment,
                is_approved=False  # نیاز به تایید مدیر
            )
            messages.success(request, 'نظر شما با موفقیت ثبت شد و پس از تایید نمایش داده می‌شود.')
        else:
            messages.error(request, 'لطفاً تمام فیلدهای ضروری را پر کنید.')
        
        return redirect('products:product_detail', slug=product.slug)
    
    return redirect('products:product_list')

def quick_view(request, product_id):
    """نمایش سریع محصول (برای AJAX)"""
    product = get_object_or_404(
        Product.objects.select_related('category', 'brand'),
        id=product_id, 
        is_active=True
    )
    
    context = {
        'product': product
    }
    return render(request, 'products/partials/quick_view.html', context)
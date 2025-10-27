from django.db.models import Count
from .models import Category

def categories_processor(request):
    """Context processor برای نمایش دسته‌بندی‌ها در تمام صفحات"""
    main_categories = Category.objects.filter(
        is_active=True,
        parent__isnull=True
    ).annotate(
        product_count=Count('products')
    ).filter(
        product_count__gt=0
    ).order_by('display_order', 'name')
    
    return {
        'main_categories': main_categories,
    }
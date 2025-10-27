from django.contrib import admin
from .models import Category, Brand, Product, ProductImage, ProductVariant

class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = ['image', 'alt_text', 'is_main', 'order']
    classes = ['collapse']

class ProductVariantInline(admin.TabularInline):
    model = ProductVariant
    extra = 1
    fields = ['size', 'bra_size', 'color', 'sku', 'stock_quantity', 'price_adjustment', 'is_active']
    classes = ['collapse']

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'gender', 'parent', 'is_active', 'display_order', 'created_at']
    list_filter = ['gender', 'is_active', 'created_at']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ['is_active', 'display_order']
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('name', 'slug', 'description', 'gender', 'parent')
        }),
        ('تصویر', {
            'fields': ('image',),
            'classes': ('collapse',)
        }),
        ('تنظیمات', {
            'fields': ('is_active', 'display_order')
        }),
    )

@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ['name', 'country', 'is_active', 'created_at']
    list_filter = ['country', 'is_active', 'created_at']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ['is_active']

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = [
        'name', 
        'product_type', 
        'category', 
        'brand',
        'price', 
        'get_final_price',
        'stock_quantity',
        'is_active',
        'is_featured',
        'created_at'
    ]
    list_filter = [
        'product_type',
        'category',
        'brand', 
        'is_active',
        'is_featured',
        'is_bestseller',
        'color',
        'material',
        'created_at'
    ]
    search_fields = ['name', 'description', 'sku']
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ['price', 'stock_quantity', 'is_active', 'is_featured']
    readonly_fields = ['view_count', 'purchase_count', 'created_at', 'updated_at']
    inlines = [ProductImageInline, ProductVariantInline]
    
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': (
                'name', 'slug', 'product_type', 'description', 'short_description',
                'category', 'brand', 'sku'
            )
        }),
        ('قیمت‌گذاری', {
            'fields': (
                'price', 'compare_price', 'discount_percentage', 'cost_price'
            ),
            'classes': ('collapse',)
        }),
        ('موجودی', {
            'fields': ('stock_quantity', 'low_stock_threshold'),
            'classes': ('collapse',)
        }),
        ('ویژگی‌های فنی', {
            'fields': (
                'size', 'bra_size', 'color', 'material', 'material_composition'
            )
        }),
        ('ویژگی‌های تخصصی', {
            'fields': (
                'is_wireless', 'is_padded', 'is_push_up', 
                'has_lace', 'is_seamless', 'support_level'
            ),
            'classes': ('collapse',)
        }),
        ('تصویر اصلی', {
            'fields': ('main_image',),
            'classes': ('collapse',)
        }),
        ('وضعیت‌ها', {
            'fields': ('is_active', 'is_featured', 'is_bestseller', 'is_new')
        }),
        ('اطلاعات مراقبت', {
            'fields': ('care_instructions', 'warranty_info'),
            'classes': ('collapse',)
        }),
        ('آمار', {
            'fields': ('view_count', 'purchase_count'),
            'classes': ('collapse',)
        }),
    )

    def get_final_price(self, obj):
        return f"{obj.get_final_price():,} تومان"
    get_final_price.short_description = 'قیمت نهایی'

@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ['product', 'image', 'is_main', 'order', 'created_at']
    list_filter = ['is_main', 'created_at']
    list_editable = ['is_main', 'order']
    search_fields = ['product__name', 'alt_text']

@admin.register(ProductVariant)
class ProductVariantAdmin(admin.ModelAdmin):
    list_display = ['product', 'size', 'bra_size', 'color', 'sku', 'stock_quantity', 'get_final_price', 'is_active']
    list_filter = ['size', 'bra_size', 'color', 'is_active']
    search_fields = ['product__name', 'sku']
    list_editable = ['stock_quantity', 'is_active']

    def get_final_price(self, obj):
        return f"{obj.get_final_price():,} تومان"
    get_final_price.short_description = 'قیمت نهایی'
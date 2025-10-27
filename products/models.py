from django.db import models
from django.utils.text import slugify
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.urls import reverse

class Category(models.Model):
    """دسته‌بندی‌های اصلی لباس زیر"""
    GENDER_CHOICES = [
        ('men', 'مردانه'),
        ('women', 'زنانه'),
        ('unisex', 'یونیسکس'),
    ]
    
    name = models.CharField(max_length=100, verbose_name='نام دسته‌بندی')
    slug = models.SlugField(unique=True, verbose_name='اسلاگ')
    description = models.TextField(blank=True, verbose_name='توضیحات')
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, verbose_name='جنسیت')
    image = models.ImageField(upload_to='categories/%Y/%m/%d/', blank=True, null=True, verbose_name='تصویر دسته‌بندی')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, blank=True, null=True, related_name='children', verbose_name='دسته‌بندی والد')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    display_order = models.PositiveIntegerField(default=0, verbose_name='ترتیب نمایش')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='آخرین بروزرسانی')

    class Meta:
        verbose_name = 'دسته‌بندی'
        verbose_name_plural = 'دسته‌بندی‌ها'
        ordering = ['display_order', 'name']
        indexes = [
            models.Index(fields=['is_active', 'gender']),
        ]

    def __str__(self):
        return f"{self.name} ({self.get_gender_display()})"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('products:category_detail', args=[self.slug])
    
    def get_all_children(self):
        """همه زیردسته‌ها را به صورت بازگشتی برمی‌گرداند"""
        children = list(self.children.filter(is_active=True))
        for child in self.children.filter(is_active=True):
            children.extend(child.get_all_children())
        return children
    
    def get_all_products(self):
        """همه محصولات این دسته و زیردسته‌ها را برمی‌گرداند"""
        from django.db.models import Q
        categories = [self] + self.get_all_children()
        return Product.objects.filter(
            category__in=categories, 
            is_active=True
        ).distinct()

class Brand(models.Model):
    """برندهای لباس زیر"""
    name = models.CharField(max_length=100, unique=True, verbose_name='نام برند')
    slug = models.SlugField(unique=True, verbose_name='اسلاگ')
    description = models.TextField(blank=True, verbose_name='توضیحات برند')
    logo = models.ImageField(upload_to='brands/%Y/%m/%d/', blank=True, null=True, verbose_name='لوگو برند')
    country = models.CharField(max_length=50, blank=True, verbose_name='کشور سازنده')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')

    class Meta:
        verbose_name = 'برند'
        verbose_name_plural = 'برندها'
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)

class Product(models.Model):
    """محصولات لباس زیر"""
    
    # انواع لباس زیر
    PRODUCT_TYPE_CHOICES = [
        ('panty', 'شورت زنانه'),
        ('bra', 'سوتین'),
        ('boxer', 'شورت مردانه'),
        ('brief', 'شورت مردانه معمولی'),
        ('boxer_brief', 'شورت مردانه ورزشی'),
        ('bikini', 'بیکینی'),
        ('thong', 'تنگ'),
        ('boyshort', 'شورت کوتاه زنانه'),
        ('camisole', 'شلوارک زیر'),
        ('shapewear', 'شپی‌ور'),
        ('sports_bra', 'سوتین ورزشی'),
        ('lingerie_set', 'ست لباس زیر'),
        ('sleepwear', 'لباس خواب'),
        ('swimwear', 'لباس شنا'),
        ('maternity', 'لباس زیر بارداری'),
    ]

    # سایزهای تخصصی لباس زیر
    SIZE_CHOICES = [
        ('XXS', 'XXS - بسیار کوچک'),
        ('XS', 'XS - کوچک'),
        ('S', 'S - متوسط کوچک'),
        ('M', 'M - متوسط'),
        ('L', 'L - بزرگ'),
        ('XL', 'XL - بسیار بزرگ'),
        ('XXL', 'XXL - دو برابر بزرگ'),
        ('XXXL', 'XXXL - سه برابر بزرگ'),
        ('4XL', '4XL - چهار برابر بزرگ'),
        ('5XL', '5XL - پنج برابر بزرگ'),
    ]

    # سایزهای سوتین (حرفه‌ای) - ارتقا یافته تا 95
    BRA_SIZE_CHOICES = [
        # سایز 28
        ('28A', '28A'), ('28B', '28B'), ('28C', '28C'), ('28D', '28D'), ('28DD', '28DD'),
        ('28E', '28E'), ('28F', '28F'), ('28G', '28G'),
        
        # سایز 30
        ('30A', '30A'), ('30B', '30B'), ('30C', '30C'), ('30D', '30D'), ('30DD', '30DD'),
        ('30E', '30E'), ('30F', '30F'), ('30G', '30G'), ('30H', '30H'),
        
        # سایز 32
        ('32A', '32A'), ('32B', '32B'), ('32C', '32C'), ('32D', '32D'), ('32DD', '32DD'),
        ('32E', '32E'), ('32F', '32F'), ('32G', '32G'), ('32H', '32H'), ('32I', '32I'),
        
        # سایز 34
        ('34A', '34A'), ('34B', '34B'), ('34C', '34C'), ('34D', '34D'), ('34DD', '34DD'),
        ('34E', '34E'), ('34F', '34F'), ('34G', '34G'), ('34H', '34H'), ('34I', '34I'), ('34J', '34J'),
        
        # سایز 36
        ('36A', '36A'), ('36B', '36B'), ('36C', '36C'), ('36D', '36D'), ('36DD', '36DD'),
        ('36E', '36E'), ('36F', '36F'), ('36G', '36G'), ('36H', '36H'), ('36I', '36I'), ('36J', '36J'),
        
        # سایز 38
        ('38A', '38A'), ('38B', '38B'), ('38C', '38C'), ('38D', '38D'), ('38DD', '38DD'),
        ('38E', '38E'), ('38F', '38F'), ('38G', '38G'), ('38H', '38H'), ('38I', '38I'), ('38J', '38J'),
        ('38K', '38K'),
        
        # سایز 40
        ('40A', '40A'), ('40B', '40B'), ('40C', '40C'), ('40D', '40D'), ('40DD', '40DD'),
        ('40E', '40E'), ('40F', '40F'), ('40G', '40G'), ('40H', '40H'), ('40I', '40I'), ('40J', '40J'),
        ('40K', '40K'),
        
        # سایز 42
        ('42B', '42B'), ('42C', '42C'), ('42D', '42D'), ('42DD', '42DD'),
        ('42E', '42E'), ('42F', '42F'), ('42G', '42G'), ('42H', '42H'), ('42I', '42I'), ('42J', '42J'),
        ('42K', '42K'),
        
        # سایز 44
        ('44B', '44B'), ('44C', '44C'), ('44D', '44D'), ('44DD', '44DD'),
        ('44E', '44E'), ('44F', '44F'), ('44G', '44G'), ('44H', '44H'), ('44I', '44I'), ('44J', '44J'),
        ('44K', '44K'),
        
        # سایز 46
        ('46C', '46C'), ('46D', '46D'), ('46DD', '46DD'),
        ('46E', '46E'), ('46F', '46F'), ('46G', '46G'), ('46H', '46H'), ('46I', '46I'), ('46J', '46J'),
        ('46K', '46K'),
        
        # سایز 48
        ('48C', '48C'), ('48D', '48D'), ('48DD', '48DD'),
        ('48E', '48E'), ('48F', '48F'), ('48G', '48G'), ('48H', '48H'), ('48I', '48I'), ('48J', '48J'),
        ('48K', '48K'),
        
        # سایز 50
        ('50C', '50C'), ('50D', '50D'), ('50DD', '50DD'),
        ('50E', '50E'), ('50F', '50F'), ('50G', '50G'), ('50H', '50H'), ('50I', '50I'), ('50J', '50J'),
        ('50K', '50K'),
        
        # سایز 52
        ('52C', '52C'), ('52D', '52D'), ('52DD', '52DD'),
        ('52E', '52E'), ('52F', '52F'), ('52G', '52G'), ('52H', '52H'), ('52I', '52I'), ('52J', '52J'),
        
        # سایز 54
        ('54C', '54C'), ('54D', '54D'), ('54DD', '54DD'),
        ('54E', '54E'), ('54F', '54F'), ('54G', '54G'), ('54H', '54H'), ('54I', '54I'),
        
        # سایز 56
        ('56C', '56C'), ('56D', '56D'), ('56DD', '56DD'),
        ('56E', '56E'), ('56F', '56F'), ('56G', '56G'),
        
        # سایز 58
        ('58C', '58C'), ('58D', '58D'), ('58DD', '58DD'),
        ('58E', '58E'), ('58F', '58F'),
        
        # سایز 60
        ('60C', '60C'), ('60D', '60D'), ('60DD', '60DD'),
        
        # سایزهای بزرگتر
        ('62C', '62C'), ('62D', '62D'), ('64C', '64C'), ('64D', '64D'),
        ('66C', '66C'), ('66D', '66D'), ('68C', '68C'), ('68D', '68D'),
        ('70C', '70C'), ('70D', '70D'), ('72C', '72C'), ('72D', '72D'),
        ('74C', '74C'), ('74D', '74D'), ('76C', '76C'), ('76D', '76D'),
        ('78C', '78C'), ('78D', '78D'), ('80C', '80C'), ('80D', '80D'),
        ('82C', '82C'), ('82D', '82D'), ('84C', '84C'), ('84D', '84D'),
        ('86C', '86C'), ('86D', '86D'), ('88C', '88C'), ('88D', '88D'),
        ('90C', '90C'), ('90D', '90D'), ('92C', '92C'), ('92D', '92D'),
        ('94C', '94C'), ('94D', '94D'), ('95C', '95C'), ('95D', '95D'),
    ]

    # رنگ‌های تخصصی
    COLOR_CHOICES = [
        ('black', 'مشکی'), ('white', 'سفید'), ('nude', 'نود'), ('beige', 'بژ'),
        ('red', 'قرمز'), ('burgundy', 'زرشکی'), ('pink', 'صورتی'), ('hot_pink', 'صورتی تند'),
        ('purple', 'بنفش'), ('lilac', 'لیلاکی'), ('blue', 'آبی'), ('navy', 'سرمه‌ای'),
        ('green', 'سبز'), ('emerald', 'زمردی'), ('yellow', 'زرد'), ('gold', 'طلایی'),
        ('brown', 'قهوه‌ای'), ('gray', 'خاکستری'), ('silver', 'نقره‌ای'),
        ('multicolor', 'چند رنگ'), ('print', 'طرح دار'),
        ('cream', 'کرم'), ('ivory', 'عاجی'), ('champagne', 'شامپاین'),
        ('rose_gold', 'رزگلد'), ('bronze', 'برنز'), ('copper', 'مس'),
    ]

    # جنس پارچه
    MATERIAL_CHOICES = [
        ('cotton', 'پنبه‌ای خالص'),
        ('microfiber', 'میکروفایبر'),
        ('silk', 'ابریشم'),
        ('lace', 'توری'),
        ('satin', 'ساتن'),
        ('modal', 'مودال'),
        ('bamboo', 'بامبو'),
        ('spandex', 'اسپندکس'),
        ('nylon', 'نایلون'),
        ('polyester', 'پلی‌استر'),
        ('cotton_blend', 'مخلوط پنبه'),
        ('silk_cotton', 'ابریشم و پنبه'),
        ('lycra', 'لایکرا'),
        ('viscose', 'ویسکوز'),
        ('tencel', 'تنسل'),
        ('organic_cotton', 'پنبه ارگانیک'),
    ]

    # اطلاعات اصلی
    name = models.CharField(max_length=200, verbose_name='نام محصول')
    slug = models.SlugField(unique=True, verbose_name='اسلاگ')
    product_type = models.CharField(max_length=20, choices=PRODUCT_TYPE_CHOICES, verbose_name='نوع محصول')
    description = models.TextField(verbose_name='توضیحات کامل')
    short_description = models.CharField(max_length=300, blank=True, verbose_name='توضیح کوتاه')
    
    # قیمت و مالی
    price = models.DecimalField(max_digits=10, decimal_places=0, verbose_name='قیمت اصلی', validators=[MinValueValidator(0)])
    compare_price = models.DecimalField(max_digits=10, decimal_places=0, blank=True, null=True, verbose_name='قیمت مقایسه‌ای')
    discount_percentage = models.PositiveIntegerField(default=0, validators=[MaxValueValidator(100)], verbose_name='درصد تخفیف')
    cost_price = models.DecimalField(max_digits=10, decimal_places=0, blank=True, null=True, verbose_name='قیمت تمام شده')
    
    # موجودی
    stock_quantity = models.PositiveIntegerField(default=0, verbose_name='موجودی')
    low_stock_threshold = models.PositiveIntegerField(default=5, verbose_name='آستانه اخطار موجودی')
    sku = models.CharField(max_length=50, unique=True, blank=True, null=True, verbose_name='کد کالا (SKU)')
    
    # دسته‌بندی و برند
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products', verbose_name='دسته‌بندی')
    brand = models.ForeignKey(Brand, on_delete=models.SET_NULL, blank=True, null=True, related_name='products', verbose_name='برند')
    
    # ویژگی‌های فنی
    size = models.CharField(max_length=10, choices=SIZE_CHOICES, blank=True, verbose_name='سایز عمومی')
    bra_size = models.CharField(max_length=10, choices=BRA_SIZE_CHOICES, blank=True, verbose_name='سایز سوتین')
    color = models.CharField(max_length=20, choices=COLOR_CHOICES, verbose_name='رنگ')
    material = models.CharField(max_length=20, choices=MATERIAL_CHOICES, verbose_name='جنس پارچه')
    material_composition = models.CharField(max_length=100, blank=True, verbose_name='ترکیبات مواد')
    
    # ویژگی‌های خاص لباس زیر
    is_wireless = models.BooleanField(default=False, verbose_name='بدون سیم')
    is_padded = models.BooleanField(default=False, verbose_name='فوم دار')
    is_push_up = models.BooleanField(default=False, verbose_name='پوش آپ')
    has_lace = models.BooleanField(default=False, verbose_name='توری دار')
    is_seamless = models.BooleanField(default=False, verbose_name='بی‌درز')
    support_level = models.CharField(max_length=20, choices=[
        ('light', 'سبک'),
        ('medium', 'متوسط'), 
        ('high', 'سنگین'),
        ('extra_high', 'خیلی سنگین')
    ], blank=True, verbose_name='سطح حمایت')
    
    # تصاویر
    main_image = models.ImageField(upload_to='products/main/%Y/%m/%d/', verbose_name='تصویر اصلی', blank=True, null=True)
    
    # وضعیت‌ها
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    is_featured = models.BooleanField(default=False, verbose_name='محصول ویژه')
    is_bestseller = models.BooleanField(default=False, verbose_name='پرفروش')
    is_new = models.BooleanField(default=True, verbose_name='جدید')
    
    # اطلاعات مراقبت
    care_instructions = models.TextField(blank=True, verbose_name='دستورات شستشو')
    warranty_info = models.TextField(blank=True, verbose_name='اطلاعات گارانتی')
    
    # آمار
    view_count = models.PositiveIntegerField(default=0, verbose_name='تعداد بازدید')
    purchase_count = models.PositiveIntegerField(default=0, verbose_name='تعداد خرید')
    
    # زمان‌ها
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='آخرین بروزرسانی')

    class Meta:
        verbose_name = 'محصول'
        verbose_name_plural = 'محصولات'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['is_active', 'is_featured']),
            models.Index(fields=['category', 'product_type']),
            models.Index(fields=['brand', 'is_active']),
            models.Index(fields=['bra_size', 'is_active']),
        ]

    def __str__(self):
        return f"{self.name} - {self.get_color_display()}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(f"{self.name} {self.color}", allow_unicode=True)
        
        if not self.sku:
            base_sku = f"{self.product_type[:3].upper()}{self.color[:3].upper()}"
            self.sku = f"{base_sku}{self.id or 'TEMP'}"
            
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('products:product_detail', args=[self.slug])

    # متدهای مربوط به قیمت
    def get_final_price(self):
        if self.discount_percentage > 0:
            discount_amount = (self.price * self.discount_percentage) / 100
            return max(self.price - discount_amount, 0)
        return self.price

    def has_discount(self):
        return self.discount_percentage > 0

    def get_discount_amount(self):
        if self.has_discount():
            return (self.price * self.discount_percentage) / 100
        return 0

    # متدهای مربوط به موجودی
    def is_in_stock(self):
        return self.stock_quantity > 0

    def is_low_stock(self):
        return 0 < self.stock_quantity <= self.low_stock_threshold

    def get_stock_status(self):
        if not self.is_in_stock():
            return "ناموجود"
        elif self.is_low_stock():
            return f"تنها {self.stock_quantity} عدد باقی مانده"
        else:
            return "موجود"

    def can_add_to_cart(self, quantity=1):
        return self.is_active and self.is_in_stock() and self.stock_quantity >= quantity

class ProductImage(models.Model):
    """تصاویر محصولات"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='products/gallery/%Y/%m/%d/', verbose_name='تصویر')
    alt_text = models.CharField(max_length=100, blank=True, verbose_name='متن جایگزین')
    is_main = models.BooleanField(default=False, verbose_name='تصویر اصلی')
    order = models.PositiveIntegerField(default=0, verbose_name='ترتیب نمایش')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'تصویر محصول'
        verbose_name_plural = 'تصاویر محصولات'
        ordering = ['order', '-is_main']

    def __str__(self):
        return f"تصویر {self.product.name}"

    def save(self, *args, **kwargs):
        if self.is_main:
            ProductImage.objects.filter(product=self.product, is_main=True).update(is_main=False)
        super().save(*args, **kwargs)

class ProductVariant(models.Model):
    """انواع مختلف یک محصول (مثلاً یک مدل در رنگ‌ها و سایزهای مختلف)"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='variants')
    size = models.CharField(max_length=10, choices=Product.SIZE_CHOICES, blank=True)
    bra_size = models.CharField(max_length=10, choices=Product.BRA_SIZE_CHOICES, blank=True)
    color = models.CharField(max_length=20, choices=Product.COLOR_CHOICES)
    sku = models.CharField(max_length=50, unique=True, verbose_name='کد کالا')
    stock_quantity = models.PositiveIntegerField(default=0, verbose_name='موجودی')
    price_adjustment = models.DecimalField(max_digits=10, decimal_places=0, default=0, verbose_name='تغییرات قیمت')
    is_active = models.BooleanField(default=True, verbose_name='فعال')

    class Meta:
        verbose_name = 'نوع محصول'
        verbose_name_plural = 'انواع محصول'
        unique_together = ['product', 'size', 'bra_size', 'color']

    def __str__(self):
        size_display = self.size or self.bra_size
        return f"{self.product.name} - {self.get_color_display()} - {size_display}"

    def get_final_price(self):
        return self.product.get_final_price() + self.price_adjustment

    def is_in_stock(self):
        return self.stock_quantity > 0

class ProductReview(models.Model):
    """مدل برای نظرات محصولات"""
    RATING_CHOICES = [
        (1, '۱ ستاره'),
        (2, '۲ ستاره'), 
        (3, '۳ ستاره'),
        (4, '۴ ستاره'),
        (5, '۵ ستاره'),
    ]
    
    product = models.ForeignKey(
        Product, 
        on_delete=models.CASCADE, 
        related_name='reviews',
        verbose_name='محصول'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name='کاربر'
    )
    rating = models.PositiveSmallIntegerField(
        choices=RATING_CHOICES,
        verbose_name='امتیاز'
    )
    title = models.CharField(max_length=200, verbose_name='عنوان نظر')
    comment = models.TextField(verbose_name='متن نظر')
    is_approved = models.BooleanField(default=False, verbose_name='تایید شده')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='آخرین بروزرسانی')

    class Meta:
        verbose_name = 'نظر محصول'
        verbose_name_plural = 'نظرات محصولات'
        ordering = ['-created_at']
        unique_together = ['product', 'user']  # هر کاربر فقط یک نظر per product

    def __str__(self):
        return f"نظر {self.user.username} برای {self.product.name}"

    def get_rating_stars(self):
        """بازگرداندن ستاره‌های امتیاز برای نمایش در تمپلیت"""
        return range(self.rating)
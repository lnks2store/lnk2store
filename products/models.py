from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator
import uuid


class Product(models.Model):
    """
    Product model for user's store
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='products',
        verbose_name="المستخدم"
    )
    
    # Basic Information
    name = models.CharField(max_length=200, verbose_name="اسم المنتج")
    description = models.TextField(verbose_name="وصف المنتج")
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
        verbose_name="السعر"
    )
    
    # Images
    main_image = models.ImageField(
        upload_to='products/',
        verbose_name="الصورة الرئيسية"
    )
    
    # Inventory
    stock_quantity = models.PositiveIntegerField(
        default=0,
        verbose_name="الكمية المتاحة"
    )
    is_available = models.BooleanField(default=True, verbose_name="متاح للبيع")
    
    # SEO
    slug = models.SlugField(max_length=200, blank=True, verbose_name="الرابط")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاريخ الإنشاء")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="تاريخ التحديث")
    
    class Meta:
        verbose_name = "منتج"
        verbose_name_plural = "المنتجات"
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name


class ProductVariant(models.Model):
    """
    Product variants (colors, sizes, etc.)
    """
    VARIANT_TYPES = [
        ('color', 'لون'),
        ('size', 'مقاس'),
        ('material', 'خامة'),
        ('style', 'نمط'),
    ]
    
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='variants',
        verbose_name="المنتج"
    )
    variant_type = models.CharField(
        max_length=20,
        choices=VARIANT_TYPES,
        verbose_name="نوع التنويع"
    )
    name = models.CharField(max_length=100, verbose_name="الاسم")
    value = models.CharField(max_length=100, verbose_name="القيمة")
    price_adjustment = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00,
        verbose_name="تعديل السعر"
    )
    stock_quantity = models.PositiveIntegerField(
        default=0,
        verbose_name="الكمية"
    )
    is_available = models.BooleanField(default=True, verbose_name="متاح")
    
    class Meta:
        verbose_name = "تنويع المنتج"
        verbose_name_plural = "تنويعات المنتجات"
        unique_together = ['product', 'variant_type', 'value']
    
    def __str__(self):
        return f"{self.product.name} - {self.get_variant_type_display()}: {self.value}"

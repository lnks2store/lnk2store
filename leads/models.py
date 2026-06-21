from django.db import models
from django.conf import settings
from django.core.validators import RegexValidator
import uuid


class Lead(models.Model):
    """
    Customer lead/order from landing page
    """
    STATUS_CHOICES = [
        ('new', 'جديد'),
        ('contacted', 'تم التواصل'),
        ('confirmed', 'مؤكد'),
        ('shipped', 'تم الشحن'),
        ('delivered', 'تم التسليم'),
        ('cancelled', 'ملغي'),
    ]
    
    # Lead Information
    lead_id = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        verbose_name="معرف الطلب"
    )
    store_owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='leads',
        verbose_name="صاحب المتجر"
    )
    
    # Customer Information
    customer_name = models.CharField(max_length=100, verbose_name="اسم العميل")
    phone_validator = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message="رقم الهاتف يجب أن يكون في الصيغة: '+999999999'. حتى 15 رقم مسموح."
    )
    customer_phone = models.CharField(
        validators=[phone_validator],
        max_length=17,
        verbose_name="رقم هاتف العميل"
    )
    customer_email = models.EmailField(
        blank=True,
        null=True,
        verbose_name="بريد العميل الإلكتروني"
    )
    
    # Product Information
    product_name = models.CharField(max_length=200, verbose_name="اسم المنتج")
    product_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="سعر المنتج"
    )
    quantity = models.PositiveIntegerField(default=1, verbose_name="الكمية")
    
    # Product Variants
    selected_color = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        verbose_name="اللون المختار"
    )
    selected_size = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        verbose_name="المقاس المختار"
    )
    
    # Additional Information
    notes = models.TextField(
        blank=True,
        null=True,
        verbose_name="ملاحظات العميل"
    )
    
    # Order Status
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='new',
        verbose_name="حالة الطلب"
    )
    
    # Financial Information
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="المبلغ الإجمالي"
    )
    commission_deducted = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00,
        verbose_name="العمولة المخصومة"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاريخ الطلب")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="تاريخ التحديث")
    
    class Meta:
        verbose_name = "طلب"
        verbose_name_plural = "الطلبات"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"طلب {self.customer_name} - {self.product_name}"
    
    @property
    def total_price(self):
        """Calculate total price including quantity"""
        return self.product_price * self.quantity

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import RegexValidator
from django.utils import timezone
import uuid
import random
import string


class CustomUser(AbstractUser):
    """
    Custom User model extending Django's AbstractUser
    """
    BUSINESS_TYPE_CHOICES = [
        ('retail', 'تجارة تجزئة'),
        ('services', 'خدمات'),
        ('food', 'مطاعم وأغذية'),
        ('fashion', 'أزياء وموضة'),
        ('tech', 'تقنية'),
        ('health', 'صحة وجمال'),
        ('education', 'تعليم'),
        ('real_estate', 'عقارات'),
        ('other', 'أخرى'),
    ]
    
    # Basic Information
    full_name = models.CharField(max_length=100, verbose_name="الاسم الكامل")
    business_type = models.CharField(
        max_length=20, 
        choices=BUSINESS_TYPE_CHOICES, 
        verbose_name="نوع النشاط"
    )
    business_name = models.CharField(
        max_length=100, 
        blank=True, 
        null=True, 
        verbose_name="اسم النشاط التجاري"
    )
    
    # Contact Information
    phone_validator = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message="رقم الهاتف يجب أن يكون في الصيغة: '+999999999'. حتى 15 رقم مسموح."
    )
    phone_number = models.CharField(
        validators=[phone_validator], 
        max_length=17, 
        blank=True, 
        null=True,
        verbose_name="رقم الهاتف"
    )
    whatsapp_number = models.CharField(
        validators=[phone_validator], 
        max_length=17, 
        blank=True, 
        null=True,
        verbose_name="رقم الواتساب"
    )
    
    # Landing Page Settings
    subdomain = models.CharField(
        max_length=50, 
        unique=True, 
        blank=True, 
        null=True,
        verbose_name="النطاق الفرعي",
        help_text="مثال: username.lnk2store.com"
    )
    logo = models.ImageField(
        upload_to='logos/', 
        blank=True, 
        null=True,
        verbose_name="الشعار"
    )
    primary_color = models.CharField(
        max_length=7, 
        default='#7B68EE',
        verbose_name="اللون الرئيسي",
        help_text="مثال: #7B68EE"
    )
    landing_page_description = models.TextField(
        blank=True, 
        null=True,
        verbose_name="وصف النشاط"
    )
    
    # Account Status
    is_verified = models.BooleanField(default=False, verbose_name="تم التحقق")
    verification_code = models.CharField(
        max_length=6, 
        blank=True, 
        null=True,
        verbose_name="كود التحقق"
    )
    verification_code_expires = models.DateTimeField(
        blank=True, 
        null=True,
        verbose_name="انتهاء كود التحقق"
    )
    
    # Subscription
    subscription_type = models.CharField(
        max_length=10,
        choices=[('free', 'مجاني'), ('pro', 'احترافي')],
        default='free',
        verbose_name="نوع الاشتراك"
    )
    subscription_expires = models.DateTimeField(
        blank=True, 
        null=True,
        verbose_name="انتهاء الاشتراك"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاريخ الإنشاء")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="تاريخ التحديث")
    
    class Meta:
        verbose_name = "مستخدم"
        verbose_name_plural = "المستخدمون"
    
    def __str__(self):
        return self.full_name or self.username
    
    @property
    def product_limit(self):
        """Get product limit based on subscription type"""
        from django.conf import settings
        if self.subscription_type == 'pro':
            return settings.PRO_PLAN_PRODUCT_LIMIT
        return settings.FREE_PLAN_PRODUCT_LIMIT
    
    def generate_verification_code(self):
        """Generate a 6-digit verification code"""
        self.verification_code = ''.join(random.choices(string.digits, k=6))
        self.verification_code_expires = timezone.now() + timezone.timedelta(minutes=10)
        self.save()
        return self.verification_code
    
    def save(self, *args, **kwargs):
        # Generate subdomain if not provided
        if not self.subdomain and self.username:
            self.subdomain = self.username.lower()
        super().save(*args, **kwargs)


class UserProfile(models.Model):
    """
    Extended user profile information
    """
    user = models.OneToOneField(
        CustomUser, 
        on_delete=models.CASCADE, 
        related_name='profile',
        verbose_name="المستخدم"
    )
    
    # Additional Information
    bio = models.TextField(blank=True, null=True, verbose_name="نبذة تعريفية")
    website = models.URLField(blank=True, null=True, verbose_name="الموقع الإلكتروني")
    facebook = models.URLField(blank=True, null=True, verbose_name="فيسبوك")
    instagram = models.URLField(blank=True, null=True, verbose_name="إنستغرام")
    twitter = models.URLField(blank=True, null=True, verbose_name="تويتر")
    
    # Notifications Settings
    email_notifications = models.BooleanField(default=True, verbose_name="تنبيهات البريد")
    whatsapp_notifications = models.BooleanField(default=True, verbose_name="تنبيهات الواتساب")
    
    # Analytics
    total_page_views = models.PositiveIntegerField(default=0, verbose_name="إجمالي المشاهدات")
    total_leads = models.PositiveIntegerField(default=0, verbose_name="إجمالي الطلبات")
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاريخ الإنشاء")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="تاريخ التحديث")
    
    class Meta:
        verbose_name = "ملف المستخدم"
        verbose_name_plural = "ملفات المستخدمين"
    
    def __str__(self):
        return f"ملف {self.user.full_name}"

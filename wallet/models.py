from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import transaction
import uuid


class Wallet(models.Model):
    """
    User wallet for managing balance and transactions
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='wallet',
        verbose_name="المستخدم"
    )
    balance = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00,
        validators=[MinValueValidator(0)],
        verbose_name="الرصيد"
    )
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاريخ الإنشاء")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="تاريخ التحديث")
    
    class Meta:
        verbose_name = "محفظة"
        verbose_name_plural = "المحافظ"
    
    def __str__(self):
        return f"محفظة {self.user.full_name} - {self.balance} جنيه"
    
    def has_sufficient_balance(self, amount):
        """Check if wallet has sufficient balance"""
        return self.balance >= amount
    
    @transaction.atomic
    def deduct_balance(self, amount, description=""):
        """Deduct amount from wallet balance"""
        if self.has_sufficient_balance(amount):
            self.balance -= amount
            self.save()
            
            # Create transaction record
            Transaction.objects.create(
                wallet=self,
                transaction_type='debit',
                amount=amount,
                description=description,
                status='completed'
            )
            return True
        return False
    
    @transaction.atomic
    def add_balance(self, amount, description=""):
        """Add amount to wallet balance"""
        self.balance += amount
        self.save()
        
        # Create transaction record
        Transaction.objects.create(
            wallet=self,
            transaction_type='credit',
            amount=amount,
            description=description,
            status='completed'
        )


class Transaction(models.Model):
    """
    Transaction history for wallet
    """
    TRANSACTION_TYPES = [
        ('credit', 'إيداع'),
        ('debit', 'خصم'),
    ]
    
    TRANSACTION_STATUS = [
        ('pending', 'في الانتظار'),
        ('completed', 'مكتمل'),
        ('failed', 'فاشل'),
        ('cancelled', 'ملغي'),
    ]
    
    wallet = models.ForeignKey(
        Wallet,
        on_delete=models.CASCADE,
        related_name='transactions',
        verbose_name="المحفظة"
    )
    transaction_id = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        verbose_name="معرف المعاملة"
    )
    transaction_type = models.CharField(
        max_length=10,
        choices=TRANSACTION_TYPES,
        verbose_name="نوع المعاملة"
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
        verbose_name="المبلغ"
    )
    description = models.TextField(verbose_name="الوصف")
    status = models.CharField(
        max_length=10,
        choices=TRANSACTION_STATUS,
        default='pending',
        verbose_name="الحالة"
    )
    
    # Payment details
    payment_method = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        verbose_name="طريقة الدفع"
    )
    payment_reference = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="مرجع الدفع"
    )
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاريخ الإنشاء")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="تاريخ التحديث")
    
    class Meta:
        verbose_name = "معاملة"
        verbose_name_plural = "المعاملات"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.get_transaction_type_display()} - {self.amount} جنيه"


class RechargeRequest(models.Model):
    """
    Recharge requests for wallet
    """
    PAYMENT_METHODS = [
        ('fawry', 'فوري'),
        ('instapay', 'إنستا باي'),
        ('vodafone_cash', 'فودافون كاش'),
        ('visa', 'فيزا'),
        ('paypal', 'باي بال'),
        ('google_pay', 'جوجل باي'),
    ]
    
    REQUEST_STATUS = [
        ('pending', 'في الانتظار'),
        ('processing', 'قيد المعالجة'),
        ('completed', 'مكتمل'),
        ('failed', 'فاشل'),
        ('cancelled', 'ملغي'),
    ]
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='recharge_requests',
        verbose_name="المستخدم"
    )
    request_id = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        verbose_name="معرف الطلب"
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(10.00)],
        verbose_name="المبلغ"
    )
    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHODS,
        verbose_name="طريقة الدفع"
    )
    status = models.CharField(
        max_length=15,
        choices=REQUEST_STATUS,
        default='pending',
        verbose_name="الحالة"
    )
    
    # Payment gateway details
    gateway_transaction_id = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="معرف المعاملة في البوابة"
    )
    gateway_response = models.JSONField(
        blank=True,
        null=True,
        verbose_name="استجابة البوابة"
    )
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاريخ الإنشاء")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="تاريخ التحديث")
    completed_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name="تاريخ الإكمال"
    )
    
    class Meta:
        verbose_name = "طلب شحن"
        verbose_name_plural = "طلبات الشحن"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"طلب شحن {self.amount} جنيه - {self.user.full_name}"

import secrets, string
from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone

def new_referral():
    return "SUP-" + "".join(secrets.choice(string.ascii_uppercase+string.digits) for _ in range(8))

def fernet():
    key=settings.CREDENTIAL_ENCRYPTION_KEY
    if not key: raise RuntimeError("CREDENTIAL_ENCRYPTION_KEY is not configured.")
    return Fernet(key.encode() if isinstance(key,str) else key)

class SupplierUser(AbstractUser):
    email=models.EmailField(unique=True)
    phone_number=models.CharField(max_length=24)
    gender=models.CharField(max_length=20,choices=[("male","Male"),("female","Female"),("prefer_not_to_say","Prefer not to say")],blank=True)
    referral_code=models.CharField(max_length=16,unique=True,blank=True)
    referred_by=models.ForeignKey("self",null=True,blank=True,on_delete=models.SET_NULL,related_name="referrals")
    joined_at=models.DateTimeField(default=timezone.now)
    is_supplier_active=models.BooleanField(default=True)
    REQUIRED_FIELDS=["email","phone_number"]
    class Meta: db_table="supplier_portal_supplieruser"
    def save(self,*args,**kwargs):
        if not self.referral_code:
            code=new_referral()
            while SupplierUser.objects.filter(referral_code=code).exists(): code=new_referral()
            self.referral_code=code
        super().save(*args,**kwargs)
    def __str__(self): return self.get_full_name() or self.username

class MailInventory(models.Model):
    STATUS=[("pending","Pending review"),("available","Available"),("reserved","Reserved"),("sold","Sold"),("rejected","Rejected")]
    supplier=models.ForeignKey(SupplierUser,on_delete=models.CASCADE,related_name="mail_stock")
    email_address=models.EmailField(db_index=True)
    encrypted_password=models.TextField()
    recovery_email=models.EmailField(blank=True)
    product_label=models.CharField(max_length=100,default="Mail account")
    supplier_price=models.DecimalField(max_digits=12,decimal_places=2,default=0)
    orbit_price=models.DecimalField(max_digits=12,decimal_places=2,default=0)
    status=models.CharField(max_length=16,choices=STATUS,default="pending",db_index=True)
    supplier_notes=models.CharField(max_length=240,blank=True)
    external_reference=models.CharField(max_length=100,blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    synced_at=models.DateTimeField(null=True,blank=True)
    class Meta:
        db_table="supplier_portal_mailinventory"
        ordering=["-created_at"]
        indexes=[models.Index(fields=["status","created_at"])]
    def set_password_value(self,raw): self.encrypted_password=fernet().encrypt(raw.encode()).decode()
    def get_password_value(self):
        try: return fernet().decrypt(self.encrypted_password.encode()).decode()
        except (InvalidToken,ValueError): raise RuntimeError("Cannot decrypt credential: verify the encryption key.")
    def __str__(self): return f"{self.email_address} ({self.status})"

class SupplierAuditLog(models.Model):
    actor=models.ForeignKey(settings.AUTH_USER_MODEL,null=True,blank=True,on_delete=models.SET_NULL)
    action=models.CharField(max_length=80)
    object_type=models.CharField(max_length=80)
    object_id=models.CharField(max_length=40)
    note=models.CharField(max_length=240,blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta:
        db_table="supplier_portal_auditlog"
        ordering=["-created_at"]

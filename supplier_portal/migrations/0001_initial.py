import django.contrib.auth.models
import django.contrib.auth.validators
import django.utils.timezone
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = [("auth", "0012_alter_user_first_name_max_length")]
    operations = [
        migrations.CreateModel(
            name="SupplierUser",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("password", models.CharField(max_length=128, verbose_name="password")),
                ("last_login", models.DateTimeField(blank=True, null=True, verbose_name="last login")),
                ("is_superuser", models.BooleanField(default=False, help_text="Designates that this user has all permissions without explicitly assigning them.", verbose_name="superuser status")),
                ("username", models.CharField(error_messages={"unique": "A user with that username already exists."}, help_text="Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only.", max_length=150, unique=True, validators=[django.contrib.auth.validators.UnicodeUsernameValidator()], verbose_name="username")),
                ("first_name", models.CharField(blank=True, max_length=150, verbose_name="first name")),
                ("last_name", models.CharField(blank=True, max_length=150, verbose_name="last name")),
                ("email", models.EmailField(max_length=254, unique=True)),
                ("is_staff", models.BooleanField(default=False, help_text="Designates whether the user can log into this admin site.", verbose_name="staff status")),
                ("is_active", models.BooleanField(default=True, help_text="Designates whether this user should be treated as active.", verbose_name="active")),
                ("date_joined", models.DateTimeField(default=django.utils.timezone.now, verbose_name="date joined")),
                ("phone_number", models.CharField(max_length=24)),
                ("gender", models.CharField(blank=True, choices=[("male", "Male"), ("female", "Female"), ("prefer_not_to_say", "Prefer not to say")], max_length=20)),
                ("referral_code", models.CharField(blank=True, max_length=16, unique=True)),
                ("joined_at", models.DateTimeField(default=django.utils.timezone.now)),
                ("is_supplier_active", models.BooleanField(default=True)),
                ("groups", models.ManyToManyField(blank=True, help_text="The groups this user belongs to.", related_name="user_set", related_query_name="user", to="auth.group", verbose_name="groups")),
                ("user_permissions", models.ManyToManyField(blank=True, help_text="Specific permissions for this user.", related_name="user_set", related_query_name="user", to="auth.permission", verbose_name="user permissions")),
                ("referred_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="referrals", to="supplier_portal.supplieruser")),
            ],
            options={"db_table": "supplier_portal_supplieruser"},
            managers=[("objects", django.contrib.auth.models.UserManager())],
        ),
        migrations.CreateModel(
            name="MailInventory",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("email_address", models.EmailField(db_index=True, max_length=254)),
                ("encrypted_password", models.TextField()),
                ("recovery_email", models.EmailField(blank=True, max_length=254)),
                ("product_label", models.CharField(default="Mail account", max_length=100)),
                ("supplier_price", models.DecimalField(decimal_places=2, default=0, max_digits=12)),
                ("orbit_price", models.DecimalField(decimal_places=2, default=0, max_digits=12)),
                ("status", models.CharField(choices=[("pending", "Pending review"), ("available", "Available"), ("reserved", "Reserved"), ("sold", "Sold"), ("rejected", "Rejected")], db_index=True, default="pending", max_length=16)),
                ("supplier_notes", models.CharField(blank=True, max_length=240)),
                ("external_reference", models.CharField(blank=True, max_length=100)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("synced_at", models.DateTimeField(blank=True, null=True)),
                ("supplier", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="mail_stock", to="supplier_portal.supplieruser")),
            ],
            options={"db_table": "supplier_portal_mailinventory", "ordering": ["-created_at"]},
        ),
        migrations.CreateModel(
            name="SupplierAuditLog",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("action", models.CharField(max_length=80)),
                ("object_type", models.CharField(max_length=80)),
                ("object_id", models.CharField(max_length=40)),
                ("note", models.CharField(blank=True, max_length=240)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL)),
            ],
            options={"db_table": "supplier_portal_auditlog", "ordering": ["-created_at"]},
        ),
        migrations.AddIndex(
            model_name="mailinventory",
            index=models.Index(fields=["status", "created_at"], name="supplierp_status_6d92a1_idx"),
        ),
    ]

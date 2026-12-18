from django import forms
from django.contrib import admin, messages
from django.contrib.auth.admin import UserAdmin
from .models import SupplierUser, MailInventory, SupplierAuditLog


@admin.register(SupplierUser)
class SupplierUserAdmin(UserAdmin):
    list_display=("username","email","phone_number","referral_code","is_supplier_active","joined_at")
    list_filter=("is_supplier_active","gender","is_staff")
    search_fields=("username","email","phone_number","referral_code")
    fieldsets=UserAdmin.fieldsets+(("Supplier profile",{"fields":("phone_number","gender","referral_code","referred_by","is_supplier_active","joined_at")}),)
    readonly_fields=("referral_code","joined_at")


class MailInventoryAdminForm(forms.ModelForm):
    password_value=forms.CharField(
        required=False,
        widget=forms.PasswordInput(render_value=False),
        help_text="Enter a new password to replace the encrypted credential. Leave blank to keep the existing value.",
    )
    class Meta:
        model=MailInventory
        fields=("supplier","email_address","recovery_email","product_label","supplier_price","orbit_price","status","supplier_notes","external_reference","password_value")


@admin.register(MailInventory)
class MailInventoryAdmin(admin.ModelAdmin):
    form=MailInventoryAdminForm
    list_display=("email_address","supplier","product_label","supplier_price","orbit_price","status","created_at")
    list_filter=("status","product_label","created_at")
    search_fields=("email_address","supplier__username","supplier__email")
    readonly_fields=("created_at","updated_at","synced_at")
    actions=["approve_stock","reject_stock"]
    def save_model(self,request,obj,form,change):
        secret=form.cleaned_data.get("password_value")
        if secret:
            obj.set_password_value(secret)
        elif not change and not obj.encrypted_password:
            raise ValueError("A password is required when creating mail inventory.")
        super().save_model(request,obj,form,change)
    @admin.action(description="Approve selected stock")
    def approve_stock(self,request,queryset):
        queryset.update(status="available")
        self.message_user(request,"Selected stock approved.",messages.SUCCESS)
    @admin.action(description="Reject selected stock")
    def reject_stock(self,request,queryset):
        queryset.update(status="rejected")
        self.message_user(request,"Selected stock rejected.",messages.WARNING)


@admin.register(SupplierAuditLog)
class AuditAdmin(admin.ModelAdmin):
    list_display=("actor","action","object_type","object_id","created_at")
    readonly_fields=("actor","action","object_type","object_id","note","created_at")
    def has_add_permission(self,request): return False
    def has_change_permission(self,request,obj=None): return False

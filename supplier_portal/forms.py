from django import forms
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from .models import SupplierUser, MailInventory

class SupplierRegistrationForm(forms.Form):
    username=forms.CharField(max_length=150)
    email=forms.EmailField()
    phone_number=forms.CharField(max_length=24)
    gender=forms.ChoiceField(required=False,choices=[("","Select gender"),("male","Male"),("female","Female"),("prefer_not_to_say","Prefer not to say")])
    referral_code_input=forms.CharField(max_length=16,required=False,label="Referral code")
    password1=forms.CharField(widget=forms.PasswordInput,label="Password")
    password2=forms.CharField(widget=forms.PasswordInput,label="Confirm password")
    def __init__(self,*args,referral_code="",**kwargs):
        super().__init__(*args,**kwargs)
        if referral_code and not self.is_bound: self.fields["referral_code_input"].initial=referral_code
        for f in self.fields.values(): f.widget.attrs.update({"class":"field","placeholder":f.label})
    def clean_username(self):
        value=self.cleaned_data["username"].strip()
        if SupplierUser.objects.filter(username__iexact=value).exists(): raise forms.ValidationError("That username is already taken.")
        return value
    def clean_email(self):
        value=self.cleaned_data["email"].strip().lower()
        if SupplierUser.objects.filter(email__iexact=value).exists(): raise forms.ValidationError("That email is already registered.")
        return value
    def clean_referral_code_input(self):
        value=self.cleaned_data.get("referral_code_input","").strip().upper()
        if value and not SupplierUser.objects.filter(referral_code=value,is_supplier_active=True).exists(): raise forms.ValidationError("Referral code not found.")
        return value
    def clean(self):
        data=super().clean()
        if data.get("password1") and data.get("password2") and data["password1"]!=data["password2"]: self.add_error("password2","Passwords do not match.")
        if data.get("password1"):
            try: validate_password(data["password1"])
            except ValidationError as e: self.add_error("password1",e)
        return data
    def save(self):
        code=self.cleaned_data.get("referral_code_input")
        ref=SupplierUser.objects.filter(referral_code=code).first() if code else None
        user=SupplierUser(username=self.cleaned_data["username"],email=self.cleaned_data["email"],phone_number=self.cleaned_data["phone_number"],gender=self.cleaned_data.get("gender",""),referred_by=ref)
        user.set_password(self.cleaned_data["password1"])
        user.save()
        return user

class MailInventoryForm(forms.ModelForm):
    password_value=forms.CharField(widget=forms.PasswordInput,label="Account password")
    class Meta:
        model=MailInventory
        fields=["email_address","recovery_email","product_label","supplier_price","supplier_notes"]
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        for f in self.fields.values(): f.widget.attrs.update({"class":"field"})

import secrets
from decimal import Decimal, InvalidOperation
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Count
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_GET
from .forms import SupplierRegistrationForm, MailInventoryForm
from .models import SupplierUser, MailInventory, SupplierAuditLog

def home(request): return render(request,"suppliers/home.html")

def register(request):
    if request.user.is_authenticated: return redirect("dashboard")
    form=SupplierRegistrationForm(request.POST or None,referral_code=request.GET.get("ref","").strip().upper())
    if request.method=="POST" and form.is_valid():
        user=form.save()
        login(request,user,backend="django.contrib.auth.backends.ModelBackend")
        messages.success(request,"Your supplier workspace is ready.")
        return redirect("dashboard")
    return render(request,"suppliers/register.html",{"form":form})

def login_view(request):
    if request.user.is_authenticated: return redirect("dashboard")
    error=""
    if request.method=="POST":
        identity=request.POST.get("identity","").strip()
        found=SupplierUser.objects.filter(email__iexact=identity).first() if "@" in identity else SupplierUser.objects.filter(username__iexact=identity).first()
        user=authenticate(request,username=found.username if found else identity,password=request.POST.get("password",""))
        if user and user.is_supplier_active: login(request,user); return redirect("dashboard")
        error="Login details were not recognised or this account is inactive."
    return render(request,"suppliers/login.html",{"error":error})

def logout_view(request): logout(request); return redirect("home")

@login_required
def dashboard(request):
    qs=MailInventory.objects.filter(supplier=request.user)
    return render(request,"suppliers/dashboard.html",{"total":qs.count(),"pending":qs.filter(status="pending").count(),"available":qs.filter(status="available").count(),"sold":qs.filter(status="sold").count(),"recent":qs[:5],"referral_url":request.build_absolute_uri(f"/register/?ref={request.user.referral_code}")})

@login_required
def inventory(request):
    return render(request,"suppliers/inventory.html",{"items":MailInventory.objects.filter(supplier=request.user)})

@login_required
def add_inventory(request):
    form=MailInventoryForm(request.POST or None)
    if request.method=="POST" and form.is_valid():
        item=form.save(commit=False); item.supplier=request.user
        item.set_password_value(form.cleaned_data["password_value"]); item.save()
        SupplierAuditLog.objects.create(actor=request.user,action="inventory_submitted",object_type="MailInventory",object_id=str(item.pk))
        messages.success(request,"Stock submitted. It will be available after staff review.")
        return redirect("inventory")
    return render(request,"suppliers/add_inventory.html",{"form":form})

def staff(user): return user.is_authenticated and user.is_staff

@login_required
@user_passes_test(staff)
def control_centre(request):
    if request.method=="POST":
        item=get_object_or_404(MailInventory,pk=request.POST.get("item_id"))
        action=request.POST.get("action")
        if action not in dict(MailInventory.STATUS): messages.error(request,"Invalid stock status.")
        else:
            item.status=action
            if action=="available":
                try: item.orbit_price=Decimal(request.POST.get("orbit_price") or "0")
                except InvalidOperation: messages.error(request,"Enter a valid ORBIT price."); return redirect("control_centre")
            item.save()
            SupplierAuditLog.objects.create(actor=request.user,action=f"stock_{action}",object_type="MailInventory",object_id=str(item.pk))
            messages.success(request,"Inventory status updated.")
        return redirect("control_centre")
    suppliers=SupplierUser.objects.annotate(stock_count=Count("mail_stock")).order_by("-joined_at")
    stats={"supplier_portal":SupplierUser.objects.count(),"stock":MailInventory.objects.count(),"available":MailInventory.objects.filter(status="available").count(),"pending":MailInventory.objects.filter(status="pending").count()}
    return render(request,"suppliers/control.html",{"items":MailInventory.objects.select_related("supplier")[:75],"supplier_portal":suppliers[:30],"stats":stats})

@require_GET
def orbit_available_mails(request):
    expected=settings.ORBIT_SYNC_TOKEN
    supplied=request.headers.get("Authorization","")
    if not expected or not secrets.compare_digest(supplied,f"Bearer {expected}"): return JsonResponse({"detail":"Unauthorized"},status=401)
    rows=MailInventory.objects.filter(status="available",supplier__is_supplier_active=True).order_by("created_at")[:250]
    items=[{"id":x.pk,"email":x.email_address,"password":x.get_password_value(),"product_label":x.product_label,"price":str(x.orbit_price),"supplier_reference":x.external_reference or f"SUPMAIL-{x.pk}"} for x in rows]
    response=JsonResponse({"count":len(items),"items":items})
    response["Cache-Control"]="no-store, private"
    response["Pragma"]="no-cache"
    return response

@require_GET
def health(request): return JsonResponse({"status":"ok","service":"orbit-supplier-hub"})

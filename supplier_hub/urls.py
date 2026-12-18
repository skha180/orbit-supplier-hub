from django.contrib import admin
from django.urls import path
from supplier_portal import views
urlpatterns = [
 path("admin/", admin.site.urls),
 path("", views.home, name="home"),
 path("register/", views.register, name="register"),
 path("login/", views.login_view, name="login"),
 path("logout/", views.logout_view, name="logout"),
 path("dashboard/", views.dashboard, name="dashboard"),
 path("inventory/", views.inventory, name="inventory"),
 path("inventory/add/", views.add_inventory, name="add_inventory"),
 path("control/", views.control_centre, name="control_centre"),
 path("api/orbit/available-mails/", views.orbit_available_mails, name="orbit_available_mails"),
 path("health/", views.health, name="health"),
]

"""project URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from app import views

urlpatterns = [
    path("index/", views.webIndex, name="web"),
    path("about/", views.about, name="web"),
    path("contact/", views.contact, name="web"),
    path("", views.loginUser, name="web"),
    path("adminLogin/", views.loginAdmin, name="web"),
    path("register/", views.register, name="web"),
    path("profile/", views.profile, name="web"),
    path("web_login/", views.webLogin, name="web"),
    path("admin_login/", views.adminLogin, name="web"),
    path("web_logout/", views.webLogout, name=""),
    path("add_register/", views.newRegister, name="home"),
    path("save_contact/", views.saveContact, name="home"),
    path("start_predict/", views.predictData),
    path("start_predict_csv/", views.predictCSV, name="predict_csv"),
    path("admin/dashboard/", views.admin_dashboard, name="admin_dashboard"),
]

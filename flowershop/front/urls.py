
from django.contrib import admin
from django.urls import path
from . import views

urlpatterns = [
    path('', views.index),
    path('authorisation', views.authorisation),
    path('registration', views.registration),
    path('account', views.account),
    path('bouquet',views.bouquet),
    path('flower', views.flower),
    ]

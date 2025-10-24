from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path
from . import views
from flowershop import settings

urlpatterns = [
    path('login/', views.login),
    path('signin/', views.signin),
    path('logout/', views.logout),
    path('account/',views.account),
    path('flower/', views.flower),
    path('flower/<int:id>', views.flower_id),
    path('package/', views.package),
    path('package/<int:id>', views.package_id),
    path('addition/', views.addition),
    path('addition/<int:id>', views.addition_id),
    path('bouquet/', views.bouquet),
    path('bouquet/<int:id>', views.bouquet_id),
    path('bouquet/flower/', views.bouquetflower),
    path('bouquet/flower/<int:id>', views.bouquetflower_id),
    path('bouquet/addition/', views.bouquetaddition),
    path('bouquet/addition/<int:id>', views.bouquetaddition_id),
    path('basket/', views.basket),
    path('feedback/', views.feedback),
    path('order/', views.order),

]

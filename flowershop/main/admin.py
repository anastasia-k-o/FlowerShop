from django.contrib import admin

from .models import *

class FlowerAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', "type", "colour")
    list_display_links = ('name',)
    search_fields = ('name', 'id')
    list_per_page = 25
    order_by = ('id',)

class AdditionAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    list_display_links = ('name',)
    search_fields = ('name', 'id')
    list_per_page = 25
    order_by = ('id',)

class PackageAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    list_display_links = ('name',)
    search_fields = ('name', 'id')
    list_per_page = 25
    order_by = ('id',)

class BouquetAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', "size", "amount", "price","package", 'photo')
    list_display_links = ('name',)
    search_fields = ('name', 'id')
    list_per_page = 25
    order_by = ('id',)

class BasketAdmin(admin.ModelAdmin):
    list_display = ('id', 'person_id', "bouquet_id")
    list_display_links = ('person_id',)
    search_fields = ('person_id', 'id')
    list_per_page = 25
    order_by = ('id',)



class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', "mark", "description", 'person_id', "bouquet_id")
    list_display_links = ('name',)
    search_fields = ('name', 'id')
    list_per_page = 25
    order_by = ('id',)

class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'person_id', "bouquet_id", "price", "count", "delivery")
    list_display_links = ('person_id',)
    search_fields = ('name', 'id')
    list_per_page = 25
    order_by = ('id',)

class PersonAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'phone', 'email' , 'password')
    list_display_links = ('name',)
    search_fields = ('name', 'id')
    list_per_page = 25
    order_by = ('id',)



admin.site.register(Flower, FlowerAdmin)
admin.site.register(Addition, AdditionAdmin)
admin.site.register(Package, PackageAdmin)
admin.site.register(Bouquet, BouquetAdmin)
admin.site.register(Basket, BasketAdmin)
admin.site.register(Feedback, FeedbackAdmin)
admin.site.register(Order, OrderAdmin)
admin.site.register(Person, PersonAdmin)
admin.site.register(BouquetFlower)
admin.site.register(BouquetAddition)


from django.urls import path
from .views import shop

urlpatterns = [
    path(page, shop, {'page': page or 'bouquet'})
    for page in ('', 'bouquet', 'flower', 'authorisation', 'registration', 'account', 'basket')
]

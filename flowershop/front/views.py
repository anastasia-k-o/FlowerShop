from django.shortcuts import render, redirect
from main.models import Basket, Bouquet, Flower, Order, Person


def shop(request, page):
    person = Person.objects.filter(pk=request.session.get('id')).first()
    if not person and page in ('account', 'basket'):
        return redirect('/authorisation')
    titles = {
        'bouquet': 'Букеты', 'flower': 'Цветы', 'registration': 'Регистрация',
        'authorisation': 'Вход', 'account': 'Личный кабинет', 'basket': 'Корзина',
    }
    context = {
        'page': page, 'person': person, 'title': titles[page],
        'home': request.path == '/',
    }
    if page == 'bouquet':
        sort = request.GET.get('sort')
        context['products'] = Bouquet.objects.filter(
            name__icontains=request.GET.get('q', '')
        ).order_by(sort if sort in ('price', '-price') else 'name')
    elif page == 'flower':
        context['flowers'] = Flower.objects.order_by('name')
    elif page == 'account':
        context['orders'] = Order.objects.filter(person_id=person).select_related('bouquet_id').order_by('-pk')
    elif page == 'basket':
        items = Basket.objects.filter(person_id=person).select_related('bouquet_id').order_by('pk')
        context.update(items=items, total=sum(item.bouquet_id.price for item in items))
    return render(request, 'front/store.html', context)

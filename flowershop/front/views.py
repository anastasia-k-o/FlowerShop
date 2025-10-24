import requests
from django.shortcuts import render, redirect

url = "http://localhost:8000"

def index(request):
    return render(request, 'front/flosun/index.html')

def authorisation(request):
    if request.method== 'GET':
        return render(request, 'front/flosun/login.html')
    if request.method== 'POST':
        username = request.POST['username']
        password = request.POST['password']
        login_data={'login': username,
                    "password": password}
        response=requests.post(url + '/api/signin/', json=login_data)
        if  response.status_code ==200:
            request.session['id'] = response.json()['id']
            return redirect('/account')
        else:
            return render(request, 'front/flosun/login.html', {'error': 'Неверный логин или пароль'})

def registration(request):
    if request.method == 'GET':
        return render(request, 'front/flosun/register.html')
    if request.method == 'POST':
        name = request.POST['name']
        email = request.POST['email']
        phone = request.POST['phone']
        password = request.POST['password']
        new_acc_data={'name':name,
                      'email':email,
                      'phone':phone,
                      'password':password}
        response=requests.post(url + '/api/login/', json=new_acc_data)
        if response.status_code == 200:
            request.session['id'] = response.json()['id']
            return redirect('/account')
        else:
            return render(request, 'front/flosun/register.html', {'error': 'Номер телефона или почта уже существуют'})


def account(request):
    id = request.session.get('id')
    if id is None:
        return redirect('/authorisation')
    else:
        return render(request, 'front/flosun/my-account.html', {'id': id})

def flower(request):
    return render(request, 'front/flosun/shop2.html')

def bouquet(request):
    if request.method == 'GET':

        response = requests.get(url + '/api/bouquet/', params={'page':request.GET.get("page", 1),'amount':request.GET.get("amount", 1),'srt':request.GET.get("srt", 'По алфавиту А-Я'),
             'min_pr': request.GET.get('min_pr'),'max_pr': request.GET.get('max_pr')})
        print(response.status_code, response.text)
        if response.status_code == 200:
            data = response.json()
            return render(request, 'front/flosun/shop.html', {'data': data})
        else:
            return render(request, 'front/flosun/shop.html', {'error': 'Ошибка при загрузке букетов'})




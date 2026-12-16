from collections import Counter
from django.db import transaction
import json
from math import ceil

from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.decorators import api_view
from django.http import JsonResponse, HttpResponse
from django.shortcuts import render, redirect
from django.contrib.auth.hashers import make_password, check_password
from rest_framework.response import Response

from .models import Person, Flower, Package, Addition, Bouquet, Basket, Feedback, Order, BouquetFlower, BouquetAddition
from .serializers import FlowerSerializer, PackageSerializer, AdditionSerializer, BouquetSerializer, BasketSerializer, \
    FeedbackSerializer, PersonSerializer, SignInSerializer, OrderSerializer, DetailedFlowerSerializer, \
    BouquetFlowerSerializer, BouquetAdditionSerializer


@swagger_auto_schema(
    method='POST',
    request_body=PersonSerializer,
    operation_summary='Create a new account',
    responses={200: 'OK'},
)
@api_view(['POST'])
def login(request):
    if request.method == 'POST':
        serializer = PersonSerializer(data=request.data)
        if serializer.is_valid():
            person_email = Person.objects.filter(email=serializer.validated_data['email']).first()
            person_phone = Person.objects.filter(phone=serializer.validated_data['phone']).first()
            if person_phone is not None:
                return HttpResponse(status=409, content="Введенный номер телефона уже существует")
            if person_email is not None:
                return HttpResponse(status=409, content="Введенная почта уже существует")
            if serializer.is_valid():
                person = serializer.save(password=make_password(serializer.validated_data['password']))
            request.session.cycle_key()
            request.session['id'] = person.id
            return Response(PersonSerializer(person).data)
        return Response(serializer.errors, status=400)

@swagger_auto_schema(
    method='POST',
    operation_summary='leave an account',
    responses={200: 'OK'},
)
@api_view(['POST'])
def logout(request):
    if request.method == 'POST':
        request.session.flush()
        return Response(status=200)

@swagger_auto_schema(
    method='POST',
    request_body=SignInSerializer,
    operation_summary='Find already a created account',
    responses={200: 'OK'},
)
@api_view(['POST'])
def signin(request):
    if request.method == 'POST':
        serializer = SignInSerializer(data=request.data)
        if serializer.is_valid():
            person1 = Person.objects.filter(email=serializer.validated_data['login']).first()
            person2 = Person.objects.filter(phone=serializer.validated_data['login']).first()
            person = person1 if person1 is not None else person2
            if person is None:
                return HttpResponse(status=401, content="Неверно введен логин")
            if not check_password(serializer.validated_data['password'], person.password):
                return HttpResponse(status=401, content="Неверно введен пароль")
            request.session.cycle_key()
            request.session['id'] = person.id
            return Response(PersonSerializer(person).data)

        return  Response(status=400)





@swagger_auto_schema(
    method='GET',
    operation_summary='filter a certain account',
    responses={200: 'OK'},
)
@swagger_auto_schema(
    method='PUT',
    operation_summary='update a certain account',
    responses={200: 'OK'},
)
@api_view(['GET', 'PUT'])
def account(request):
    id = request.session.get('id')
    if id is None:
        return HttpResponse(status=401)
    person = Person.objects.get(pk=id)
    if request.method == 'PUT':
        data = request.data
        if not check_password(data.get('password', ''), person.password):
            return Response(status=403)
        password = data.get('new_password')
        if password and password != data.get('new_password2'):
            return Response(status=400)
        fields = {k: data[k] for k in ('name', 'phone', 'email') if k in data}
        serializer = PersonSerializer(person, data=fields, partial=True)
        serializer.is_valid(raise_exception=True)
        for key in ('phone', 'email'):
            if key in fields and Person.objects.exclude(pk=id).filter(**{key: serializer.validated_data[key]}).exists():
                return Response(status=409)
        serializer.save(password=make_password(password) if password else person.password)
    return Response({'persondata': [PersonSerializer(person).data]})


@swagger_auto_schema(
    method='POST',
    request_body=FlowerSerializer,
    operation_summary='Create flower'
)
@swagger_auto_schema(
    method='GET',
    operation_summary='Get flower'
)
@api_view(['POST', 'GET'])
def flower(request):
    if request.method == 'POST':
        serializer = FlowerSerializer(data=request.data)
        if serializer.is_valid():
            flower = serializer.save()
            return Response(FlowerSerializer(flower).data)
        return Response(serializer.errors, status=400)

    if request.method == 'GET':
        data = Flower.objects.all().values('type', 'name', 'colour')
        return JsonResponse({'flowerdata': list(data)}, status=200, content_type='application/json')

@swagger_auto_schema(
    method='PUT',
    manual_parameters=[openapi.Parameter('id', openapi.IN_PATH, description="id manual param", type=openapi.TYPE_INTEGER)],
    operation_summary='update a certain flower',
    responses={200: 'OK'},
)
@swagger_auto_schema(
    method='DELETE',
    manual_parameters=[openapi.Parameter('id', openapi.IN_PATH, description="id manual param", type=openapi.TYPE_INTEGER)],
    operation_summary='delete a certain flower',
    responses={200: 'OK'},
)
@swagger_auto_schema(
    method='GET',
    manual_parameters=[openapi.Parameter('id', openapi.IN_PATH, description="id manual param", type=openapi.TYPE_INTEGER)],
    operation_summary='filter a certain flower',
    responses={200: 'OK'},
)
@api_view(['PUT','DELETE','GET'])

def flower_id(request,id):
    if request.method == 'PUT':
        serializer = FlowerSerializer(data= request.data)
        if serializer.is_valid():
            serializer.save()
    if request.method == 'DELETE':
        Flower.objects.filter(id=id).delete()
        return JsonResponse({'success_delete_flower': True}, status=200, content_type='application/json')
    if request.method == 'GET':
        data = Flower.objects.filter(id=id).values('type', 'name', 'colour')
        return JsonResponse({'flowerdata': list(data)}, status=200, content_type='application/json')




@swagger_auto_schema(
    method='POST',
    operation_summary='create new package type',
    request_body=PackageSerializer,
    responses={200: 'OK'},
)
@swagger_auto_schema(
    method='GET',
    operation_summary='get all package types',
    responses={200: 'OK'},
)
@api_view(['POST', 'GET'])
def package(request):
    if request.method == 'POST':
        serializer = PackageSerializer(data=request.data)
        if serializer.is_valid():
            package = serializer.save()
            return Response(PackageSerializer(package).data)
        return Response(serializer.errors, status=400)

    if request.method == 'GET':
        data = Package.objects.all().values('name')
        return JsonResponse({'packagedata': list(data)}, status=200, content_type='application/json')



@swagger_auto_schema(
    method='PUT',
    manual_parameters=[openapi.Parameter('id', openapi.IN_PATH, description="id manual param", type=openapi.TYPE_INTEGER)],
    operation_summary='update package data',
    responses={200: 'OK'},
)
@swagger_auto_schema(
    method='DELETE',
    manual_parameters=[openapi.Parameter('id', openapi.IN_PATH, description="id manual param", type=openapi.TYPE_INTEGER)],
    operation_summary='delete package type',
    responses={200: 'OK'},
)
@swagger_auto_schema(
    method='GET',
    manual_parameters=[openapi.Parameter('id', openapi.IN_PATH, description="id manual param", type=openapi.TYPE_INTEGER)],
    operation_summary='get package type',
    responses={200: 'OK'},
)
@api_view(['PUT','DELETE','GET'])
def package_id(request,id):
    if request.method == 'PUT':
        body = json.loads(request.body.decode('utf-8'))
        name = body['name']
        Package.objects.filter(id=id).update(name=name)
        return JsonResponse({'success': True}, status=200, content_type='application/json')
    if request.method == 'DELETE':
        Package.objects.filter(id=id).delete()
        return JsonResponse({'success': True}, status=200, content_type='application/json')
    if request.method == 'GET':
        data = Package.objects.filter(id=id).values('name')
        return JsonResponse({'packagedata': list(data)}, status=200, content_type='application/json')




@swagger_auto_schema(
    method='POST',
    operation_summary='create new addition type',
    request_body=AdditionSerializer,
    responses={200: 'OK'},
)
@swagger_auto_schema(
    method='GET',
    operation_summary='get all addition types',
    responses={200: 'OK'},
)
@api_view(['POST', 'GET'])
def addition(request):
    if request.method == 'POST':
        serializer = AdditionSerializer(data=request.data)
        if serializer.is_valid():
            addition = serializer.save()
            return Response(AdditionSerializer(addition).data)
        return Response(serializer.errors, status=400)

    if request.method == 'GET':
        data = Addition.objects.all().values('name')
        return JsonResponse({'additiondata': list(data)}, status=200, content_type='application/json')


@swagger_auto_schema(
    method='PUT',
    manual_parameters=[openapi.Parameter('id', openapi.IN_PATH, description="id manual param", type=openapi.TYPE_INTEGER)],
    operation_summary='update addition data',
    responses={200: 'OK'}
)
@swagger_auto_schema(
    method='DELETE',
    manual_parameters=[openapi.Parameter('id', openapi.IN_PATH, description="id manual param", type=openapi.TYPE_INTEGER)],
    operation_summary='delete addition type',
    responses={200: 'OK'}
)
@swagger_auto_schema(
    method="GET",
    manual_parameters=[openapi.Parameter('id', openapi.IN_PATH, description="id manual param", type=openapi.TYPE_INTEGER)],
    operation_summary='filter addition type',
    responses={200: 'OK'}
)
@api_view(['PUT','DELETE','GET'])
def addition_id(request,id):
    if request.method == 'PUT':
        body = json.loads(request.body.decode('utf-8'))
        name = body['name']
        Addition.objects.filter(id=id).update(name=name)
        return JsonResponse({'success': True}, status=200, content_type='application/json')
    if request.method == 'DELETE':
        Addition.objects.filter(id=id).delete()
        return JsonResponse({'success': True}, status=200, content_type='application/json')
    if request.method == 'GET':
        data = Addition.objects.filter(id=id).values('name')
        return JsonResponse({'additiondata': list(data)}, status=200, content_type='application/json')



@swagger_auto_schema(
    method='POST',
    operation_summary='create new bouquet',
    request_body=BouquetSerializer,
    responses={200: 'OK'}
)
@swagger_auto_schema(
    method='GET',
    operation_summary='get all bouquets',
    responses={200: 'OK'},
)
@api_view(['POST', 'GET'])
def bouquet(request):
    if request.method == 'POST':
        serializer = BouquetSerializer(data=request.data)
        if serializer.is_valid():
            bouquet = serializer.save()
            return Response(BouquetSerializer(bouquet).data)
        return Response(serializer.errors, status=400)
    if request.method == 'GET':
        bouquetupdate=Bouquet.objects
        srt = str(request.GET.get('srt', 'По алфавиту А-Я'))
        min_pr = request.GET.get('min_pr')
        max_pr = request.GET.get('max_pr')
        amount = int(request.GET.get('amount', 1))
        page = int(request.GET.get('page', 1)) - 1
        if min_pr is not None :
            bouquetupdate=bouquetupdate.filter(price__gte=int(min_pr))

        if max_pr is not None :
            bouquetupdate=bouquetupdate.filter(price__lte=int(max_pr))

        test_bouquets = bouquetupdate.order_by('price')
        if min_pr is None :
            min_pr = test_bouquets.values_list('price', flat=True).first()
        if max_pr is None :
            max_pr = test_bouquets.values_list('price', flat=True).last()

        bouquets = bouquetupdate.order_by("name")
        if srt=='По алфавиту А-Я':
            bouquets = bouquetupdate.order_by('name')
        elif srt == 'По цене по возрастанию':
            bouquets = bouquetupdate.order_by('price')
        elif srt == 'По цене по убыванию':
            bouquets = bouquetupdate.order_by('-price')
        result_detailed_inf_data=[]

        for bouquet in bouquets[page * amount : (page+1) * (amount)]:
            flowers =BouquetFlower.objects.filter(bouquet_id=bouquet).all()
            addition= BouquetAddition.objects.filter(bouquet_id=bouquet).all()
            result_detailed_inf_data.append(
                {
                    "bouquet": BouquetSerializer(bouquet).data,
                    "flowers" : FlowerSerializer([flower.flower_id for flower in flowers], many=True).data,
                    "addition" : AdditionSerializer([addit.addition_id for addit in addition] , many=True).data
                }
            )

        data = {
            'min_pr': min_pr,
            'max_pr': max_pr,
            "page" :page + 1,
            "max_page" : ceil(len(bouquets)/amount),
            "all_objects" : len(bouquets),
            "showing_start": page * amount+1,
            "showing_end": (page+1) * (amount),
            "bouquets" : result_detailed_inf_data
        }

        return JsonResponse(data, status=200, content_type='application/json', safe=False)


@swagger_auto_schema(
    method='PUT',
    manual_parameters=[openapi.Parameter('id', openapi.IN_PATH, description="id manual param", type=openapi.TYPE_INTEGER)],
    operation_summary='update bouquet data',
    responses={200: 'OK'}
)
@swagger_auto_schema(
    method='DELETE',
    manual_parameters=[openapi.Parameter('id', openapi.IN_PATH, description="id manual param", type=openapi.TYPE_INTEGER)],
    operation_summary='delete bouquet type',
    responses={200: 'OK'})
@swagger_auto_schema(
    method='GET',
    manual_parameters=[openapi.Parameter('id', openapi.IN_PATH, description="id manual param", type=openapi.TYPE_INTEGER)],
    operation_summary='filter bouquet type',
    responses={200: 'OK'}   )
@api_view(['PUT','DELETE','GET'])
def bouquet_id(request,id):
    if request.method == 'PUT':
        body = json.loads(request.body.decode('utf-8'))
        name = body['name']
        size = body['size']
        amount = body['amount']
        price = body['price']
        package = Package.objects.filter(id=body['package']).value('name')
        photo = body['photo']
        Bouquet.objects.filter(id=id).update(name=name, size=size, amount=amount, price=price, package=package, photo=photo)
        return JsonResponse({'success': True}, status=200, content_type='application/json')
    if request.method == 'DELETE':
        Bouquet.objects.filter(id=id).delete()
        return JsonResponse({'success': True}, status=200, content_type='application/json')
    if request.method == 'GET':
        data = Bouquet.objects.filter(id=id).values('name','size','amount','price','package','photo')
        return JsonResponse({'bouquetdata': list(data)}, status=200, content_type='application/json')


@swagger_auto_schema(
    method='POST',
    operation_summary='create connection bouquet and flower',
    request_body=BouquetFlowerSerializer,
    responses={200: 'OK'}
)
@api_view(['POST'])
def bouquetflower(request):
    body = json.loads(request.body.decode('utf-8'))
    bouquet_id = body['bouquet_id']
    flower_id = body['flower_id']
    try:
        bouquet=Bouquet.objects.get(id=bouquet_id)
        flower= Flower.objects.get(id=flower_id)
    except Flower.DoesNotExist:
        return JsonResponse({'error': 'Flower not found'}, status=404, content_type='application/json')
    except Bouquet.DoesNotExist:
        return JsonResponse({'error': 'Bouquet not found'}, status=404, content_type='application/json')
    res=BouquetFlower(bouquet_id=bouquet, flower_id=flower)
    res.save()
    return JsonResponse(BouquetSerializer(bouquet).data, status=200, content_type='application/json')


@swagger_auto_schema(
    method='DELETE',
    operation_summary='delete connection bouquet and flower',
    manual_parameters=[
        openapi.Parameter('id', openapi.IN_PATH, description="id manual param", type=openapi.TYPE_INTEGER)],
    responses={200: 'OK'}
)
@api_view(['DELETE'])
def bouquetflower_id(request, id):
    if request.method == 'DELETE':
        BouquetFlower.objects.filter(id=id).delete()
        return JsonResponse({'success': True}, status=200, content_type='application/json')


@swagger_auto_schema(
    method='POST',
    operation_summary='create connection bouquet and addition',
    request_body=BouquetAdditionSerializer,
    responses={200: 'OK'}
)
@api_view(['POST'])
def bouquetaddition(request):
    body=json.loads(request.body.decode('utf-8'))
    bouquet_id=body['bouquet_id']
    addition_id=body['addition_id']
    try:
        bouquet=Bouquet.objects.get(id=bouquet_id)
        addition=Addition.objects.get(id=addition_id)
    except Addition.DoesNotExist:
        return JsonResponse({'error': 'Addition not found'}, status=404, content_type='application/json')
    except Bouquet.DoesNotExist:
        return JsonResponse({'error': 'Bouquet not found'}, status=404, content_type='application/json')

    res=BouquetAddition(bouquet_id=bouquet, addition_id=addition)
    res.save()
    return JsonResponse(BouquetSerializer(bouquet).data, status=200, content_type='application/json')


@swagger_auto_schema(
    method='DELETE',
    operation_summary='delete connection bouquet and addition',
    manual_parameters=[
        openapi.Parameter('id', openapi.IN_PATH, description="id manual param", type=openapi.TYPE_INTEGER)],
    responses={200: 'OK'}
)
@api_view(['DELETE'])
def bouquetaddition_id(request, id):
    if request.method == 'DELETE':
        BouquetAddition.objects.filter(id=id).delete()
        return JsonResponse({'success': True}, status=200, content_type='application/json')


@swagger_auto_schema(
    method='POST',
    operation_summary='create a backet for shopping',
    request_body=BasketSerializer,
    responses={200: 'OK'}
)
@swagger_auto_schema(
     method='GET',
    operation_summary='filter a certain backet',
    responses={200: 'OK'}
)
@swagger_auto_schema(
    method='DELETE',
    operation_summary='delete a certain backet',
    responses={200: 'OK'}
)
@api_view(['POST', 'GET', 'DELETE'])
def basket(request):
    user = request.session.get('id')
    if not user:
        return Response(status=401)
    items = Basket.objects.filter(person_id=user)
    if request.method == 'POST':
        serializer = BasketSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(person_id_id=user)
        return Response(serializer.data)
    if request.method == 'DELETE':
        if 'item' in request.GET:
            items = items.filter(pk=request.GET['item'])
        items.delete()
    return Response({'basketdata': BasketSerializer(items, many=True).data})


@swagger_auto_schema(
    method='POST',
    operation_summary='create a new feedback',
    request_body=FeedbackSerializer,
    responses={200: 'OK'},
)
@swagger_auto_schema(
    method='GET',
    operation_summary='filter a certain feedback',
    responses={200: 'OK'}
)
@api_view(['POST', 'GET'])
def feedback(request):
    if request.method == 'POST':
        serializer = FeedbackSerializer(data=request.data)
        if serializer.is_valid():
            feedback = serializer.save()
            return Response(FeedbackSerializer(feedback).data)
        return Response(serializer.errors, status=400)
    id = request.session.get('id')
    if request.method == 'GET':
        data = Feedback.objects.filter(person_id=id).values('mark','name','description')
        return JsonResponse({'feedbackdata': list(data)}, status=200, content_type='application/json')
    if request.method == 'DELETE':
        Feedback.objects.filter(person_id=id).delete()
        return JsonResponse({'success': True}, status=200, content_type='application/json')



@api_view(['POST', 'GET'])
def order(request):
    user = request.session.get('id')
    if not user:
        return Response(status=401)
    if request.method == 'POST':
        address = str(request.data.get('delivery') or '').strip()
        if not address:
            return Response(status=400)
        with transaction.atomic():
            items = list(Basket.objects.select_for_update().filter(person_id=user).order_by('pk'))
            if not items:
                return Response(status=400)
            counts = Counter(item.bouquet_id_id for item in items)
            products = list(Bouquet.objects.select_for_update().filter(pk__in=counts).order_by('pk'))
            if any(product.amount < counts[product.pk] for product in products):
                return Response(status=409)
            for product in products:
                quantity = counts[product.pk]
                Order.objects.create(person_id_id=user, bouquet_id=product, count=quantity,
                                     price=product.price * quantity, delivery=address, ispay=False)
                product.amount -= quantity
                product.save(update_fields=['amount'])
            Basket.objects.filter(pk__in=[item.pk for item in items]).delete()
    orders = Order.objects.filter(person_id=user).order_by('-pk')
    return Response({'orderdata': OrderSerializer(orders, many=True).data})

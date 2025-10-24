from rest_framework import serializers
from .models import Flower, Addition, Package, Bouquet, Feedback, Order, Person, BouquetFlower, BouquetAddition
# from ..flowershop import settings



class PersonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Person
        fields = '__all__'

class SignInSerializer(serializers.ModelSerializer):
    login = serializers.CharField()
    class Meta:
        model = Person
        fields = ['login', 'password']

    def get_login(self, *args, **kwargs):
        return self.context['request'].data.get('login', None)
    def set_login(self, *args, **kwargs):
        self.login = kwargs.pop('login', None)


class FlowerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Flower
        fields = '__all__'



class AdditionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Addition
        fields = '__all__'
    def update(self, instance, validated_data):
        instance.name = validated_data.get('name', instance.name)
        instance.save()
        return instance

class PackageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Package
        fields = '__all__'

    def update(self, instance, validated_data):
        instance.name = validated_data.get('name', instance.name)
        instance.save()
        return instance

class BouquetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Bouquet
        fields = '__all__'
    def update(self, instance, validated_data):
        instance.name = validated_data.get('name', instance.name)
        instance.size = validated_data.get('size', instance.size)
        instance.package = validated_data.get('package', instance.package)
        instance.photo = validated_data.get('photo', instance.photo)
        instance.price = validated_data.get('price', instance.price)
        instance.amount = validated_data.get('amount', instance.amount)
        instance.save()
        return instance

    # def to_representation(self, instance):
    #     representation = super().to_representation(instance)
    #     if instance.photo:
    #         representation['photo'] = settings.DOMAIN + settings.MEDIA_URL + str(instance.photo)
    #     return representation


class DetailedFlowerSerializer(serializers.ModelSerializer):
    flowers = FlowerSerializer(many=True)
    additions = AdditionSerializer(many=True)
    class Meta:
        model = Bouquet
        fields = '__all__'

class BouquetFlowerSerializer(serializers.ModelSerializer):
    class Meta:
        model = BouquetFlower
        fields = '__all__'

class BouquetAdditionSerializer(serializers.ModelSerializer):
    class Meta:
        model = BouquetAddition
        fields = '__all__'

class BasketSerializer(serializers.ModelSerializer):
    class Meta:
        model = Bouquet
        fields = '__all__'

class FeedbackSerializer(serializers.ModelSerializer):
    class Meta:
        model = Feedback
        fields = '__all__'

class OrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = '__all__'
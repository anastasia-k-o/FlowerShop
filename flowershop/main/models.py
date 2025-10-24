from django.db import models

class Flower(models.Model):
    type=models.CharField(max_length=50)
    name=models.CharField(max_length=100)
    colour=models.CharField(max_length=50)

class Addition(models.Model):
    name=models.CharField(max_length=50)

class Package(models.Model):
    name=models.CharField(max_length=50)
    def __str__(self):
        return f"Упаковка: {self.name}"


class Bouquet(models.Model):
    name=models.CharField(max_length=50)
    size=models.CharField()
    amount=models.IntegerField()
    price=models.IntegerField()
    package=models.ForeignKey(Package, on_delete=models.CASCADE)
    # photo = models.CharField()
    photo=models.ImageField(upload_to="bouquets/")

    def __str__(self):
        return f"Букет {self.name}"


class BouquetFlower(models.Model):
    bouquet_id=models.ForeignKey(Bouquet, on_delete=models.CASCADE)
    flower_id=models.ForeignKey(Flower, on_delete=models.CASCADE)

    def __str__(self):
        return f"Цветок {self.flower_id.name} для букета {self.bouquet_id.name}"


class BouquetAddition(models.Model):
    bouquet_id = models.ForeignKey(Bouquet, on_delete=models.CASCADE)
    addition_id = models.ForeignKey(Addition, on_delete=models.CASCADE)

class Person(models.Model):
    name=models.CharField(max_length=50)
    phone=models.CharField()
    email=models.CharField()
    password=models.CharField()



class Basket(models.Model):
    person_id=models.ForeignKey(Person, on_delete=models.CASCADE)
    bouquet_id=models.ForeignKey(Bouquet, on_delete=models.CASCADE)

class Order(models.Model):
    person_id=models.ForeignKey(Person, on_delete=models.CASCADE)
    bouquet_id=models.ForeignKey(Bouquet, on_delete=models.CASCADE)
    count=models.IntegerField()
    price=models.IntegerField()
    delivery=models.CharField()
    ispay=models.BooleanField()

class Feedback(models.Model):
    person_id=models.ForeignKey(Person, on_delete=models.CASCADE)
    bouquet_id=models.ForeignKey(Bouquet, on_delete=models.CASCADE)
    mark=models.IntegerField()
    name=models.CharField(max_length=100)
    description = models.CharField(max_length=500)
    


from django.db import migrations


def populate(apps, schema_editor):
    Flower = apps.get_model('main', 'Flower')
    Addition = apps.get_model('main', 'Addition')
    Bouquet = apps.get_model('main', 'Bouquet')
    BouquetFlower = apps.get_model('main', 'BouquetFlower')
    BouquetAddition = apps.get_model('main', 'BouquetAddition')

    for bouquet_name, kind, variety, colour, extra in [
        ('Рассвет', 'Роза', 'Фридом', 'Красный', 'Атласная лента'),
        ('Акварель', 'Роза', 'Мисти Бабблс', 'Розовый', 'Эвкалипт'),
        ('Акварель', 'Гвоздика', 'Лиззи', 'Розовый', 'Открытка'),
        ('Ромашки', 'Ромашка', 'Матрикария', 'Белый', 'Джутовый шпагат'),
        ('Вдохновение', 'Тюльпан', 'Барселона', 'Розовый', 'Атласная лента'),
    ]:
        flower, _ = Flower.objects.get_or_create(type=kind, name=variety, colour=colour)
        addition, _ = Addition.objects.get_or_create(name=extra)
        bouquet = Bouquet.objects.filter(name=bouquet_name).first()
        if bouquet:
            BouquetFlower.objects.get_or_create(bouquet_id=bouquet, flower_id=flower)
            BouquetAddition.objects.get_or_create(bouquet_id=bouquet, addition_id=addition)


class Migration(migrations.Migration):
    dependencies = [('main', '0003_demo')]
    operations = [migrations.RunPython(populate, migrations.RunPython.noop)]

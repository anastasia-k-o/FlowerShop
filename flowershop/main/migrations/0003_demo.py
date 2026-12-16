from django.db import migrations


def populate(apps, schema_editor):
    Bouquet = apps.get_model('main', 'Bouquet')
    if Bouquet.objects.exists():
        return
    package = apps.get_model('main', 'Package').objects.create(name='Крафт')
    for name, price, filename in [
        ('Рассвет', 2450, '1659887497_17212876.jpg'),
        ('Акварель', 3200, '25wqm9cz63xouxpwzbc3yyc54yi29uwr.jpeg'),
        ('Ромашки', 1800, 'romashky-v-krafte.jpg'),
        ('Вдохновение', 2750, 'wr_pnsw8duk.jpg'),
    ]:
        Bouquet.objects.create(name=name, price=price, size='M', amount=20,
                               package=package, photo='bouquets/' + filename)


class Migration(migrations.Migration):
    dependencies = [('main', '0002_alter_bouquet_photo')]
    operations = [migrations.RunPython(populate, migrations.RunPython.noop)]

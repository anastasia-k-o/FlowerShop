from django.db import migrations


def add_sizes(apps, schema_editor):
    Bouquet = apps.get_model('main', 'Bouquet')
    for original, name, size, price in [
        ('Акварель', 'Акварель мини', 'S', 2100),
        ('Вдохновение', 'Вдохновение макси', 'L', 3850),
        ('Рассвет', 'Рассвет макси', 'L', 3500),
        ('Ромашки', 'Ромашки мини', 'S', 1200),
    ]:
        source = Bouquet.objects.filter(name=original, size='M').first()
        if not source or Bouquet.objects.filter(name=name).exists():
            continue
        variant = Bouquet.objects.create(
            name=name, size=size, price=price, amount=10,
            package_id=source.package_id, photo=source.photo.name,
        )
        for model, field in [('BouquetFlower', 'flower_id'), ('BouquetAddition', 'addition_id')]:
            Link = apps.get_model('main', model)
            for link in Link.objects.filter(bouquet_id=source):
                Link.objects.create(bouquet_id=variant, **{field: getattr(link, field)})


class Migration(migrations.Migration):
    dependencies = [('main', '0004_catalog')]
    operations = [migrations.RunPython(add_sizes, migrations.RunPython.noop)]

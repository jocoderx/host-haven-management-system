from django.db import migrations


def create_goan_fooditems(apps, schema_editor):
    FoodItem = apps.get_model('core', 'FoodItem')
    items = [
        {
            'name': 'Goan Fish Curry Rice',
            'description': 'Spicy coconut-based fish curry served with steamed rice.',
            'price': '220.00',
        },
        {
            'name': 'Prawn Balchao',
            'description': 'Tangy and spicy Goan prawn pickle, rich tomato-based masala.',
            'price': '350.00',
        },
        {
            'name': 'Pork Vindaloo',
            'description': 'Classic Goan pork curry with vinegar and spices.',
            'price': '380.00',
        },
        {
            'name': 'Goan Sorpotel',
            'description': 'Slow-cooked pork dish with vinegar and spices, church-influenced recipe.',
            'price': '360.00',
        },
        {
            'name': 'Chicken Xacuti',
            'description': 'Rich aromatic chicken curry with coconut and roasted spices.',
            'price': '320.00',
        },
        {
            'name': 'Fish Recheado',
            'description': 'Fish stuffed with tangy recheado masala and pan-fried.',
            'price': '300.00',
        },
        {
            'name': 'Prawn Curry',
            'description': 'Goan-style prawn curry in coconut milk and spices.',
            'price': '340.00',
        },
        {
            'name': 'Chicken Cafreal',
            'description': 'Green masala marinated chicken, deep-flavored and spicy.',
            'price': '330.00',
        },
        {
            'name': 'Goan Pork Sausages (Chouriço)',
            'description': 'Smoky and spicy Goan sausages, great as a starter.',
            'price': '280.00',
        },
        {
            'name': 'Bebinca (Goan Dessert)',
            'description': 'Traditional multilayered coconut and egg sweet dessert.',
            'price': '150.00',
        },
        {
            'name': 'Prawn Rawa Fry',
            'description': 'Crispy prawns coated in semolina and fried to perfection.',
            'price': '360.00',
        },
        {
            'name': 'Goan Vegetable Curry',
            'description': 'Local vegetables cooked in Goan coconut curry.',
            'price': '200.00',
        },
    ]

    for it in items:
        FoodItem.objects.update_or_create(name=it['name'], defaults={
            'description': it['description'],
            'price': it['price'],
            'available': True,
        })


def remove_goan_fooditems(apps, schema_editor):
    FoodItem = apps.get_model('core', 'FoodItem')
    names = [
        'Goan Fish Curry Rice',
        'Prawn Balchao',
        'Pork Vindaloo',
        'Goan Sorpotel',
        'Chicken Xacuti',
        'Fish Recheado',
        'Prawn Curry',
        'Chicken Cafreal',
        'Goan Pork Sausages (Chouriço)',
        'Bebinca (Goan Dessert)',
        'Prawn Rawa Fry',
        'Goan Vegetable Curry',
    ]
    FoodItem.objects.filter(name__in=names).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0007_alter_room_availability'),
    ]

    operations = [
        migrations.RunPython(create_goan_fooditems, remove_goan_fooditems),
    ]

from django.db import migrations


def fix_availability(apps, schema_editor):
    Room = apps.get_model('core', 'Room')
    for room in Room.objects.all():
        val = getattr(room, 'availability', None)
        if val is None:
            # keep None
            continue
        # If value is already strictly True/False, skip
        if val in (True, False):
            continue
        # Otherwise coerce to bool and save
        room.availability = bool(val)
        room.save(update_fields=['availability'])


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0004_remove_room_occupancy_room_availability'),
    ]

    operations = [
        migrations.RunPython(fix_availability, migrations.RunPython.noop),
    ]

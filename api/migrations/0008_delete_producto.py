from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("api", "0007_calificacion"),
    ]

    operations = [
        migrations.DeleteModel(
            name="Producto",
        ),
    ]

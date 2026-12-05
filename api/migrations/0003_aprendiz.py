import django.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("api", "0002_profesor"),
    ]

    operations = [
        migrations.CreateModel(
            name="Aprendiz",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("nombre", models.CharField(max_length=150)),
                ("documento", models.CharField(max_length=50, unique=True)),
                (
                    "edad",
                    models.PositiveSmallIntegerField(
                        validators=[
                            django.core.validators.MinValueValidator(0),
                            django.core.validators.MaxValueValidator(120),
                        ]
                    ),
                ),
                ("creado_en", models.DateTimeField(auto_now_add=True)),
                ("correo", models.EmailField(max_length=254, unique=True)),
                ("telefono", models.CharField(max_length=30)),
                ("direccion", models.CharField(max_length=255)),
            ],
            options={
                "verbose_name": "Aprendiz",
                "verbose_name_plural": "Aprendices",
                "ordering": ["nombre"],
            },
        ),
    ]

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("api", "0003_aprendiz"),
    ]

    operations = [
        migrations.CreateModel(
            name="Modalidad",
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
                (
                    "tipo",
                    models.CharField(
                        choices=[
                            ("Formación Titulada", "Formación Titulada"),
                            ("Formación Complementaria", "Formación Complementaria"),
                        ],
                        max_length=40,
                    ),
                ),
                ("nivel", models.CharField(blank=True, default="", max_length=100)),
                (
                    "certificacion",
                    models.CharField(blank=True, default="", max_length=150),
                ),
            ],
            options={
                "verbose_name": "Modalidad",
                "verbose_name_plural": "Modalidades",
                "ordering": ["tipo", "nivel", "certificacion"],
            },
        ),
    ]

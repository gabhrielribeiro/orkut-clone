from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('usuarios', '0011_visitaperfil')]

    operations = [
        migrations.AddField(
            model_name='visitaperfil', name='visto_em',
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]

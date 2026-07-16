from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('usuarios', '0013_depoimento')]

    operations = [
        migrations.AddField(
            model_name='comunidade', name='imagem',
            field=models.ImageField(blank=True, null=True, upload_to='comunidades/'),
        ),
    ]

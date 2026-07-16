from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('usuarios', '0015_notificacao'),
    ]

    operations = [
        migrations.AddField(
            model_name='postagemcomunidade',
            name='imagem',
            field=models.ImageField(blank=True, null=True, upload_to='postagens_comunidade/'),
        ),
    ]

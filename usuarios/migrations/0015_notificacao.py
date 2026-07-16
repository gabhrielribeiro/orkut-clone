from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('usuarios', '0014_comunidade_imagem'),
    ]
    operations = [
        migrations.CreateModel(name='Notificacao', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('mensagem', models.CharField(max_length=255)), ('url', models.CharField(blank=True, max_length=255)),
            ('lida_em', models.DateTimeField(blank=True, null=True)), ('criada_em', models.DateTimeField(auto_now_add=True)),
            ('ator', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='notificacoes_geradas', to=settings.AUTH_USER_MODEL)),
            ('usuario', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='notificacoes', to=settings.AUTH_USER_MODEL)),
        ], options={'ordering': ['-criada_em']}),
    ]

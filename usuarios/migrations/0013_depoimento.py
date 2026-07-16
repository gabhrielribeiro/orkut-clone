from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('usuarios', '0012_visitaperfil_visto_em'),
    ]
    operations = [
        migrations.CreateModel(name='Depoimento', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('status', models.CharField(choices=[('P', 'Pendente'), ('A', 'Aprovado')], default='P', max_length=1)),
            ('mensagem', models.TextField(max_length=1000)), ('criado_em', models.DateTimeField(auto_now_add=True)),
            ('autor', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='depoimentos_enviados', to=settings.AUTH_USER_MODEL)),
            ('destinatario', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='depoimentos_recebidos', to=settings.AUTH_USER_MODEL)),
        ], options={'ordering': ['-criado_em']}),
    ]

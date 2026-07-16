from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('usuarios', '0010_foto'),
    ]

    operations = [
        migrations.CreateModel(
            name='VisitaPerfil',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('visitado_em', models.DateTimeField(auto_now=True)),
                ('perfil_visitado', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='visitas_recebidas', to=settings.AUTH_USER_MODEL)),
                ('visitante', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='perfis_visitados', to=settings.AUTH_USER_MODEL)),
            ], options={'ordering': ['-visitado_em']},
        ),
        migrations.AddConstraint(model_name='visitaperfil', constraint=models.UniqueConstraint(fields=('visitante', 'perfil_visitado'), name='visita_perfil_unica')),
    ]

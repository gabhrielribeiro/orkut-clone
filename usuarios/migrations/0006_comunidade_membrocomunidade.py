from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('usuarios', '0005_recado'),
    ]

    operations = [
        migrations.CreateModel(
            name='Comunidade',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nome', models.CharField(max_length=80)), ('descricao', models.TextField(blank=True, max_length=500)),
                ('categoria', models.CharField(blank=True, max_length=50)), ('criada_em', models.DateTimeField(auto_now_add=True)),
                ('criador', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='comunidades_criadas', to=settings.AUTH_USER_MODEL)),
            ], options={'ordering': ['nome']},
        ),
        migrations.CreateModel(
            name='MembroComunidade',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('entrou_em', models.DateTimeField(auto_now_add=True)),
                ('comunidade', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='membros', to='usuarios.comunidade')),
                ('usuario', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='comunidades_participando', to=settings.AUTH_USER_MODEL)),
            ], options={'ordering': ['-entrou_em']},
        ),
        migrations.AddConstraint(model_name='membrocomunidade', constraint=models.UniqueConstraint(fields=('comunidade', 'usuario'), name='membro_comunidade_unico')),
    ]

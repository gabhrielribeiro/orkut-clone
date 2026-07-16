from django.contrib import admin
from . models import Perfil, Amizade, Recado, Comunidade, MembroComunidade, PostagemComunidade, RespostaPostagemComunidade

class PerfilAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'foto_perfil')
    search_fields = ('usuario__username', )
    list_filter = ('usuario', )
    ordem = ('usuario', )


# Register your models here.
admin.site.register(Perfil, PerfilAdmin)

@admin.register(Amizade)
class AmizadeAdmin(admin.ModelAdmin):
    list_display = ('solicitante', 'destinatario', 'status', 'criada_em')
    list_filter = ('status',)
    search_fields = ('solicitante__username', 'destinatario__username')


@admin.register(Recado)
class RecadoAdmin(admin.ModelAdmin):
    list_display = ('autor', 'destinatario', 'criado_em')
    search_fields = ('autor__username', 'destinatario__username', 'mensagem')
    list_filter = ('criado_em',)


@admin.register(Comunidade)
class ComunidadeAdmin(admin.ModelAdmin):
    list_display = ('nome', 'categoria', 'criador', 'criada_em')
    search_fields = ('nome', 'categoria')


@admin.register(MembroComunidade)
class MembroComunidadeAdmin(admin.ModelAdmin):
    list_display = ('comunidade', 'usuario', 'entrou_em')


@admin.register(PostagemComunidade)
class PostagemComunidadeAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'comunidade', 'autor', 'criada_em')
    search_fields = ('titulo', 'mensagem')


@admin.register(RespostaPostagemComunidade)
class RespostaPostagemComunidadeAdmin(admin.ModelAdmin):
    list_display = ('postagem', 'autor', 'criada_em')

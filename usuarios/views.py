from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from django.contrib.auth import login, logout
from django.contrib.messages import constants
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator
from django.utils import timezone
from datetime import datetime, timezone as datetime_timezone

CATEGORIAS_COMUNIDADE = (
    'Amizades', 'Arte e Cultura', 'Cinema e TV', 'Esportes', 'Família',
    'Games', 'Humor', 'Música', 'Relacionamentos', 'Tecnologia',
    'Viagens', 'Animais', 'Educação', 'Saúde e Bem-estar', 'Outros',
)
from .models import Amizade, Recado, Perfil, Comunidade, MembroComunidade, PostagemComunidade, RespostaPostagemComunidade, MensagemPrivada, Foto, VisitaPerfil, Depoimento, Notificacao
from .forms import PerfilConfiguracaoForm


def criar_notificacao(usuario, ator, mensagem, url=''):
    if usuario != ator:
        Notificacao.objects.create(usuario=usuario, ator=ator, mensagem=mensagem, url=url)


# Create your views here.
def login_view(request):
    if request.method == 'GET':
        if request.user.is_authenticated:
            return redirect('perfil', request.user.id)
        
        return render(request, 'login.html')
    
    elif request.method == 'POST':
        username = request.POST.get('username')
        senha = request.POST.get('password')
        
        usuario = authenticate(request, username=username, password=senha)
        
        if not usuario:
            messages.add_message(request, constants.ERROR, 'Usuario ou senha incorretos. ')
            return redirect('login')
        
        
        login(request, usuario)
        return redirect('perfil', request.user.id)
    


def logout_view(request):
    if request.method == 'GET':

        logout(request)

    return redirect('login')


@login_required
def jogar(request):
    """Tela local inspirada no clássico jogo social Colheita Feliz."""
    return render(request, 'fazenda_mania.html', {'usuario': request.user})

def cadastro(request):
    if request.method == 'GET':
        return render(request, 'cadastro.html')
    
    elif request.method == 'POST':
        username = request.POST.get('username')
        senha = request.POST.get('password')
        confirm_senha = request.POST.get('confirmar_password')

        if not username or not senha or not confirm_senha:
            messages.add_message(request, constants.ERROR, 'Prencha todos os campos ')
            return redirect('cadastro')

        if len(senha) < 5:
            messages.add_message(request, constants.ERROR, 'Sua senha tem que ser maior que 5 digitos')
            return redirect('cadastro')
        
        if senha != confirm_senha:
             messages.add_message(request, constants.ERROR, 'Senhas não são iguais.')
             return redirect('cadastro')
        

        usuario = User.objects.filter(username=username)

        if usuario:
            messages.add_message(request, constants.ERROR, 'Esse usuario ja existe!')
            return redirect('cadastro')
        
        User.objects.create_user(username=username, password=senha)

        return redirect('login')



@login_required(login_url='login')
def perfil(request, id):
    usuario = get_object_or_404(User, id=id)
    if request.user != usuario:
        VisitaPerfil.objects.update_or_create(
            visitante=request.user, perfil_visitado=usuario, defaults={'visto_em': None}
        )
    amizades = Amizade.objects.filter(status=Amizade.ACEITA).filter(
        Q(solicitante=usuario) | Q(destinatario=usuario)
    ).select_related('solicitante__perfil', 'destinatario__perfil')
    amigos = [
        amizade.destinatario if amizade.solicitante_id == usuario.id else amizade.solicitante
        for amizade in amizades
    ]
    amizade_atual = None
    if request.user != usuario:
        amizade_atual = Amizade.objects.filter(
            Q(solicitante=request.user, destinatario=usuario) |
            Q(solicitante=usuario, destinatario=request.user)
        ).first()
    pode_ver_interacoes = request.user == usuario or (
        amizade_atual is not None and amizade_atual.status == Amizade.ACEITA
    )
    solicitacoes_recebidas = []
    if request.user == usuario:
        solicitacoes_recebidas = Amizade.objects.filter(
            destinatario=request.user, status=Amizade.PENDENTE
        ).select_related('solicitante')
    comunidades_usuario = Comunidade.objects.filter(membros__usuario=usuario).distinct()
    visitas_nao_vistas = 0
    if request.user == usuario:
        visitas_nao_vistas = VisitaPerfil.objects.filter(
            perfil_visitado=request.user, visto_em__isnull=True
        ).count()

    return render(request, 'perfil.html', {
        'usuario': usuario,
        'amigos': amigos,
        'amizade_atual': amizade_atual,
        'pode_ver_interacoes': pode_ver_interacoes,
        'solicitacoes_recebidas': solicitacoes_recebidas,
        'comunidades_usuario': comunidades_usuario,
        'visitas_nao_vistas': visitas_nao_vistas,
    })


@login_required(login_url='login')
def visitantes(request):
    visitas = VisitaPerfil.objects.filter(perfil_visitado=request.user).select_related('visitante__perfil')
    VisitaPerfil.objects.filter(perfil_visitado=request.user, visto_em__isnull=True).update(visto_em=timezone.now())
    return render(request, 'visitantes.html', {'usuario': request.user, 'visitas': visitas})


@login_required(login_url='login')
def depoimentos(request, id):
    usuario = get_object_or_404(User, id=id)
    aprovados = Depoimento.objects.filter(destinatario=usuario, status=Depoimento.APROVADO).select_related('autor__perfil')
    pendentes = Depoimento.objects.none()
    if request.user == usuario:
        pendentes = Depoimento.objects.filter(destinatario=usuario, status=Depoimento.PENDENTE).select_related('autor__perfil')
    return render(request, 'depoimentos.html', {'usuario': usuario, 'depoimentos': aprovados, 'pendentes': pendentes})


@login_required(login_url='login')
@require_POST
def enviar_depoimento(request, id):
    destinatario = get_object_or_404(User, id=id)
    mensagem = request.POST.get('mensagem', '').strip()
    if destinatario == request.user:
        messages.error(request, 'Você não pode enviar um depoimento para si mesmo.')
    elif mensagem:
        Depoimento.objects.create(autor=request.user, destinatario=destinatario, mensagem=mensagem)
        criar_notificacao(
            destinatario,
            request.user,
            'enviou um depoimento para você.',
            f'/depoimentos/{destinatario.id}/',
        )
        messages.success(request, 'Depoimento enviado para aprovação.')
    return redirect('depoimentos', id=destinatario.id)


@login_required(login_url='login')
@require_POST
def moderar_depoimento(request, id, acao):
    depoimento = get_object_or_404(Depoimento, id=id, destinatario=request.user)
    if acao == 'aprovar':
        depoimento.status = Depoimento.APROVADO
        depoimento.save(update_fields=['status'])
    elif acao in ('recusar', 'excluir'):
        depoimento.delete()
    return redirect('depoimentos', id=request.user.id)


@login_required(login_url='login')
def configuracoes(request):
    perfil_usuario, _ = Perfil.objects.get_or_create(usuario=request.user)
    if request.method == 'POST':
        form = PerfilConfiguracaoForm(request.POST, request.FILES, instance=perfil_usuario)
        if form.is_valid():
            form.save()
            messages.success(request, 'Configurações salvas com sucesso.')
            return redirect('configuracoes')
    else:
        form = PerfilConfiguracaoForm(instance=perfil_usuario)

    amizades = Amizade.objects.filter(status=Amizade.ACEITA).filter(
        Q(solicitante=request.user) | Q(destinatario=request.user)
    ).select_related('solicitante__perfil', 'destinatario__perfil')
    amigos = [
        amizade.destinatario if amizade.solicitante_id == request.user.id else amizade.solicitante
        for amizade in amizades
    ]
    solicitacoes_recebidas = Amizade.objects.filter(
        destinatario=request.user, status=Amizade.PENDENTE
    ).select_related('solicitante__perfil')

    return render(request, 'configuracoes.html', {
        'usuario': request.user,
        'form': form,
        'amigos': amigos,
        'solicitacoes_recebidas': solicitacoes_recebidas,
    })


@login_required(login_url='login')
def amigos(request):
    busca = request.GET.get('busca', '').strip()
    filtro = request.GET.get('filtro', 'todos')
    amizades_aceitas = Amizade.objects.filter(status=Amizade.ACEITA).filter(
        Q(solicitante=request.user) | Q(destinatario=request.user)
    ).select_related('solicitante__perfil', 'destinatario__perfil')
    amigos_lista = [
        {'usuario': amizade.destinatario if amizade.solicitante_id == request.user.id else amizade.solicitante,
         'amizade': amizade}
        for amizade in amizades_aceitas
    ]

    if busca:
        termo = busca.casefold()
        amigos_lista = [
            amigo for amigo in amigos_lista
            if termo in amigo['usuario'].username.casefold()
            or termo in amigo['usuario'].perfil.cidade.casefold()
        ]

    pendentes = Amizade.objects.filter(
        destinatario=request.user, status=Amizade.PENDENTE
    ).select_related('solicitante__perfil')
    enviados = Amizade.objects.filter(
        solicitante=request.user, status=Amizade.PENDENTE
    ).select_related('destinatario__perfil')
    usuarios_excluidos = {request.user.id}
    for amizade in amizades_aceitas:
        usuarios_excluidos.add(amizade.solicitante_id)
        usuarios_excluidos.add(amizade.destinatario_id)
    for amizade in pendentes:
        usuarios_excluidos.add(amizade.solicitante_id)
    for amizade in enviados:
        usuarios_excluidos.add(amizade.destinatario_id)
    sugestoes = User.objects.exclude(id__in=usuarios_excluidos).select_related('perfil').order_by('username')
    if busca:
        sugestoes = sugestoes.filter(
            Q(username__icontains=busca) | Q(perfil__cidade__icontains=busca)
        )

    if filtro == 'pendentes':
        itens = [{'usuario': amizade.solicitante, 'amizade': amizade} for amizade in pendentes]
    elif filtro == 'enviados':
        itens = [{'usuario': amizade.destinatario, 'amizade': amizade} for amizade in enviados]
    elif filtro == 'encontrar':
        # Na página do próprio usuário não há um segundo perfil para comparar.
        itens = [{'usuario': usuario} for usuario in sugestoes]
    else:
        filtro = 'todos'
        itens = amigos_lista

    pagina = Paginator(itens, 12).get_page(request.GET.get('pagina'))
    return render(request, 'amigos.html', {
        'usuario': request.user,
        'amigos_pagina': pagina,
        'busca': busca,
        'filtro': filtro,
        'total_amigos': len(amigos_lista),
        'total_pendentes': pendentes.count(),
        'total_enviados': enviados.count(),
        'amigos': [amigo['usuario'] for amigo in amigos_lista],
        'solicitacoes_recebidas': pendentes,
    })


@login_required(login_url='login')
def comunidades(request):
    busca = request.GET.get('busca', '').strip()
    categoria = request.GET.get('categoria', '').strip()
    comunidades_lista = Comunidade.objects.select_related('criador').prefetch_related('membros')
    if busca:
        comunidades_lista = comunidades_lista.filter(Q(nome__icontains=busca) | Q(descricao__icontains=busca))
    if categoria:
        comunidades_lista = comunidades_lista.filter(categoria__iexact=categoria)

    if request.method == 'POST':
        nome = request.POST.get('nome', '').strip()
        descricao = request.POST.get('descricao', '').strip()
        nova_categoria = request.POST.get('categoria', '').strip()
        imagem = request.FILES.get('imagem')
        if not nome or not imagem:
            messages.error(request, 'Informe o nome e escolha uma imagem para a comunidade.')
        else:
            comunidade = Comunidade.objects.create(
                nome=nome, imagem=imagem, descricao=descricao, categoria=nova_categoria, criador=request.user
            )
            MembroComunidade.objects.create(comunidade=comunidade, usuario=request.user)
            messages.success(request, 'Comunidade criada com sucesso.')
            return redirect('comunidade_detalhe', id=comunidade.id)

    categorias = CATEGORIAS_COMUNIDADE
    minhas_comunidades = Comunidade.objects.filter(membros__usuario=request.user).distinct()
    pagina = Paginator(comunidades_lista, 12).get_page(request.GET.get('pagina'))
    return render(request, 'comunidades.html', {
        'usuario': request.user, 'comunidades_pagina': pagina, 'busca': busca,
        'categoria_atual': categoria, 'categorias': categorias,
        'minhas_comunidades': minhas_comunidades,
    })


@login_required(login_url='login')
def comunidade_detalhe(request, id):
    comunidade = get_object_or_404(Comunidade, id=id)
    participante = MembroComunidade.objects.filter(comunidade=comunidade, usuario=request.user).exists()
    membros = comunidade.membros.select_related('usuario__perfil')
    postagens = comunidade.postagens.select_related('autor__perfil').prefetch_related('respostas__autor__perfil')
    minhas_comunidades = Comunidade.objects.filter(membros__usuario=request.user).distinct()
    return render(request, 'comunidade_detalhe.html', {
        'usuario': request.user, 'comunidade': comunidade, 'participante': participante,
        'membros': membros, 'postagens': postagens, 'minhas_comunidades': minhas_comunidades,
    })


@login_required(login_url='login')
@require_POST
def participar_comunidade(request, id):
    comunidade = get_object_or_404(Comunidade, id=id)
    MembroComunidade.objects.get_or_create(comunidade=comunidade, usuario=request.user)
    return redirect('comunidade_detalhe', id=id)


@login_required(login_url='login')
@require_POST
def sair_comunidade(request, id):
    comunidade = get_object_or_404(Comunidade, id=id)
    MembroComunidade.objects.filter(comunidade=comunidade, usuario=request.user).delete()
    return redirect('comunidade_detalhe', id=id)


@login_required(login_url='login')
@require_POST
def criar_postagem_comunidade(request, id):
    comunidade = get_object_or_404(Comunidade, id=id)
    if not MembroComunidade.objects.filter(comunidade=comunidade, usuario=request.user).exists():
        messages.error(request, 'Você precisa participar da comunidade para publicar.')
    else:
        titulo = request.POST.get('titulo', '').strip()
        mensagem = request.POST.get('mensagem', '').strip()
        if not titulo or not mensagem:
            messages.error(request, 'Preencha o título e a mensagem da postagem.')
        else:
            postagem = PostagemComunidade.objects.create(
                comunidade=comunidade,
                autor=request.user,
                titulo=titulo,
                mensagem=mensagem,
                imagem=request.FILES.get('imagem'),
            )
            for membro in comunidade.membros.select_related('usuario'):
                criar_notificacao(membro.usuario, request.user, f'criou um tópico em {comunidade.nome}', f'/comunidades/{comunidade.id}/')
            messages.success(request, 'Postagem publicada.')
    return redirect('comunidade_detalhe', id=id)


@login_required(login_url='login')
@require_POST
def responder_postagem_comunidade(request, id):
    postagem = get_object_or_404(PostagemComunidade.objects.select_related('comunidade'), id=id)
    if not MembroComunidade.objects.filter(comunidade=postagem.comunidade, usuario=request.user).exists():
        messages.error(request, 'Você precisa participar da comunidade para responder.')
    else:
        mensagem = request.POST.get('mensagem', '').strip()
        if mensagem:
            RespostaPostagemComunidade.objects.create(postagem=postagem, autor=request.user, mensagem=mensagem)
            criar_notificacao(postagem.autor, request.user, f'respondeu seu tópico em {postagem.comunidade.nome}', f'/comunidades/{postagem.comunidade.id}/')
        else:
            messages.error(request, 'Escreva uma resposta antes de enviar.')
    return redirect('comunidade_detalhe', id=postagem.comunidade_id)


@login_required(login_url='login')
def buscar(request):
    termo = request.GET.get('q', '').strip()
    pessoas = User.objects.none()
    comunidades_encontradas = Comunidade.objects.none()
    if termo:
        pessoas = User.objects.select_related('perfil').filter(
            Q(username__icontains=termo) | Q(perfil__cidade__icontains=termo)
        ).exclude(id=request.user.id)[:20]
        comunidades_encontradas = Comunidade.objects.filter(
            Q(nome__icontains=termo) | Q(descricao__icontains=termo) | Q(categoria__icontains=termo)
        )[:20]
    return render(request, 'busca.html', {
        'usuario': request.user, 'termo': termo, 'pessoas': pessoas,
        'comunidades_encontradas': comunidades_encontradas,
    })


@login_required(login_url='login')
def comunidades_usuario_json(request, id):
    usuario = get_object_or_404(User, id=id)
    comunidades = Comunidade.objects.filter(membros__usuario=usuario).distinct().values('id', 'nome')[:12]
    return JsonResponse({'comunidades': list(comunidades)})


@login_required(login_url='login')
def notificacoes(request):
    itens = Notificacao.objects.filter(usuario=request.user).select_related('ator__perfil')
    itens.filter(lida_em__isnull=True).update(lida_em=timezone.now())
    return render(request, 'notificacoes.html', {'usuario': request.user, 'notificacoes': itens})


@login_required(login_url='login')
def notificacoes_json(request):
    itens = Notificacao.objects.filter(usuario=request.user, lida_em__isnull=True)
    return JsonResponse({'quantidade': itens.count()})


def _amigos_do_usuario(usuario):
    amizades = Amizade.objects.filter(status=Amizade.ACEITA).filter(
        Q(solicitante=usuario) | Q(destinatario=usuario)
    ).select_related('solicitante__perfil', 'destinatario__perfil')
    return [
        amizade.destinatario if amizade.solicitante_id == usuario.id else amizade.solicitante
        for amizade in amizades
    ]


def _sao_amigos(usuario, outro_usuario):
    return Amizade.objects.filter(status=Amizade.ACEITA).filter(
        Q(solicitante=usuario, destinatario=outro_usuario) |
        Q(solicitante=outro_usuario, destinatario=usuario)
    ).exists()


@login_required(login_url='login')
def mensagens(request):
    amigos = _amigos_do_usuario(request.user)
    conversas = []
    for amigo in amigos:
        ultima = MensagemPrivada.objects.filter(
            Q(remetente=request.user, destinatario=amigo) |
            Q(remetente=amigo, destinatario=request.user)
        ).order_by('-criada_em').first()
        conversas.append({
            'amigo': amigo,
            'ultima': ultima,
            'nao_lidas': MensagemPrivada.objects.filter(
                remetente=amigo, destinatario=request.user, lida_em__isnull=True
            ).count(),
        })
    conversas.sort(key=lambda item: item['ultima'].criada_em if item['ultima'] else datetime.min.replace(tzinfo=datetime_timezone.utc), reverse=True)
    return render(request, 'mensagens.html', {'usuario': request.user, 'conversas': conversas})


@login_required(login_url='login')
def chat(request, id):
    amigo = get_object_or_404(User, id=id)
    if not _sao_amigos(request.user, amigo):
        messages.error(request, 'Você só pode enviar mensagens para amigos.')
        return redirect('amigos')
    historico = MensagemPrivada.objects.filter(
        Q(remetente=request.user, destinatario=amigo) |
        Q(remetente=amigo, destinatario=request.user)
    ).select_related('remetente__perfil')
    historico.filter(remetente=amigo, destinatario=request.user, lida_em__isnull=True).update(lida_em=timezone.now())
    return render(request, 'chat.html', {'usuario': request.user, 'amigo': amigo, 'historico': historico, 'amigos': _amigos_do_usuario(request.user)})


@login_required(login_url='login')
@require_POST
def enviar_mensagem_privada(request, id):
    amigo = get_object_or_404(User, id=id)
    if not _sao_amigos(request.user, amigo):
        messages.error(request, 'Você só pode enviar mensagens para amigos.')
        return redirect('amigos')
    texto = request.POST.get('mensagem', '').strip()
    if texto:
        MensagemPrivada.objects.create(remetente=request.user, destinatario=amigo, mensagem=texto)
        criar_notificacao(amigo, request.user, 'enviou uma mensagem privada para você', f'/mensagens/{request.user.id}/')
    return redirect('chat', id=amigo.id)


@login_required(login_url='login')
def atualizar_chat(request, id):
    amigo = get_object_or_404(User, id=id)
    if not _sao_amigos(request.user, amigo):
        return JsonResponse({'erro': 'Amizade necessária.'}, status=403)
    historico = MensagemPrivada.objects.filter(
        Q(remetente=request.user, destinatario=amigo) |
        Q(remetente=amigo, destinatario=request.user)
    )
    historico.filter(remetente=amigo, destinatario=request.user, lida_em__isnull=True).update(lida_em=timezone.now())
    return JsonResponse({'mensagens': [
        {
            'id': mensagem.id,
            'remetente_id': mensagem.remetente_id,
            'mensagem': mensagem.mensagem,
            'criada_em': timezone.localtime(mensagem.criada_em).strftime('%d/%m %H:%M'),
        }
        for mensagem in historico
    ]})


@login_required(login_url='login')
def fotos(request, id):
    usuario = get_object_or_404(User, id=id)
    if request.method == 'POST':
        if usuario != request.user:
            messages.error(request, 'Você só pode adicionar fotos ao seu perfil.')
        else:
            imagem = request.FILES.get('imagem')
            legenda = request.POST.get('legenda', '').strip()
            if imagem:
                Foto.objects.create(usuario=request.user, imagem=imagem, legenda=legenda)
                messages.success(request, 'Foto adicionada com sucesso.')
            else:
                messages.error(request, 'Escolha uma foto para enviar.')
        return redirect('fotos', id=usuario.id)
    amizades = Amizade.objects.filter(status=Amizade.ACEITA).filter(
        Q(solicitante=usuario) | Q(destinatario=usuario)
    ).select_related('solicitante__perfil', 'destinatario__perfil')
    amigos = [amizade.destinatario if amizade.solicitante_id == usuario.id else amizade.solicitante for amizade in amizades]
    return render(request, 'fotos.html', {
        'usuario': usuario, 'fotos': usuario.fotos.all(), 'amigos': amigos,
    })


@login_required(login_url='login')
@require_POST
def excluir_foto(request, id):
    foto = get_object_or_404(Foto, id=id)
    perfil_id = foto.usuario_id
    if foto.usuario == request.user:
        foto.imagem.delete(save=False)
        foto.delete()
        messages.success(request, 'Foto excluída.')
    return redirect('fotos', id=perfil_id)


@login_required(login_url='login')
def recados(request, id):
    usuario = get_object_or_404(User, id=id)
    amizades = Amizade.objects.filter(status=Amizade.ACEITA).filter(
        Q(solicitante=usuario) | Q(destinatario=usuario)
    ).select_related('solicitante__perfil', 'destinatario__perfil')
    amigos = [
        amizade.destinatario if amizade.solicitante_id == usuario.id else amizade.solicitante
        for amizade in amizades
    ]
    solicitacoes_recebidas = []
    if request.user == usuario:
        solicitacoes_recebidas = Amizade.objects.filter(
            destinatario=request.user, status=Amizade.PENDENTE
        ).select_related('solicitante__perfil')

    recados_recebidos = Recado.objects.filter(destinatario=usuario).select_related(
        'autor__perfil', 'destinatario__perfil'
    )
    resposta_para = None
    resposta_id = request.GET.get('responder')
    if resposta_id:
        resposta_para = recados_recebidos.filter(id=resposta_id).first()

    return render(request, 'recados.html', {
        'usuario': usuario,
        'amigos': amigos,
        'solicitacoes_recebidas': solicitacoes_recebidas,
        'recados': recados_recebidos,
        'resposta_para': resposta_para,
    })


@login_required(login_url='login')
@require_POST
def enviar_recado(request, id):
    destinatario = get_object_or_404(User, id=id)
    mensagem = request.POST.get('mensagem', '').strip()
    if not mensagem:
        messages.error(request, 'Escreva um recado antes de enviar.')
    elif len(mensagem) > 500:
        messages.error(request, 'O recado pode ter no máximo 500 caracteres.')
    else:
        Recado.objects.create(autor=request.user, destinatario=destinatario, mensagem=mensagem)
        messages.success(request, 'Recado enviado com sucesso.')
    return redirect('recados', id=destinatario.id)


@login_required(login_url='login')
@require_POST
def excluir_recado(request, id):
    recado = get_object_or_404(Recado, id=id)
    perfil_id = recado.destinatario_id
    if request.user not in (recado.autor, recado.destinatario):
        messages.error(request, 'Você não tem permissão para excluir este recado.')
    else:
        recado.delete()
        messages.success(request, 'Recado excluído.')
    return redirect('recados', id=perfil_id)


@login_required(login_url='login')
@require_POST
def enviar_solicitacao_amizade(request, id):
    destinatario = get_object_or_404(User, id=id)
    if destinatario == request.user:
        messages.error(request, 'VocÃª nÃ£o pode adicionar a si mesmo.')
    elif Amizade.objects.filter(
        Q(solicitante=request.user, destinatario=destinatario) |
        Q(solicitante=destinatario, destinatario=request.user)
    ).exists():
        messages.info(request, 'JÃ¡ existe uma solicitaÃ§Ã£o ou amizade entre vocÃªs.')
    else:
        Amizade.objects.create(solicitante=request.user, destinatario=destinatario)
        criar_notificacao(destinatario, request.user, 'enviou uma solicitação de amizade', f'/perfil/{request.user.id}/')
        messages.success(request, 'SolicitaÃ§Ã£o de amizade enviada.')
    return redirect('perfil', id=destinatario.id)


@login_required(login_url='login')
@require_POST
def responder_solicitacao_amizade(request, id, resposta):
    solicitacao = get_object_or_404(
        Amizade, id=id, destinatario=request.user, status=Amizade.PENDENTE
    )
    if resposta == 'aceitar':
        solicitacao.status = Amizade.ACEITA
        solicitacao.save(update_fields=['status'])
        messages.success(request, 'Amizade aceita.')
    elif resposta == 'recusar':
        solicitacao.delete()
        messages.info(request, 'SolicitaÃ§Ã£o recusada.')
    else:
        messages.error(request, 'Resposta invÃ¡lida.')
    return redirect('perfil', id=solicitacao.solicitante_id)


@login_required(login_url='login')
@require_POST
def cancelar_solicitacao_amizade(request, id):
    solicitacao = get_object_or_404(
        Amizade, id=id, solicitante=request.user, status=Amizade.PENDENTE
    )
    perfil_id = solicitacao.destinatario_id
    solicitacao.delete()
    messages.info(request, 'SolicitaÃ§Ã£o cancelada.')
    return redirect('perfil', id=perfil_id)


@login_required(login_url='login')
@require_POST
def remover_amizade(request, id):
    amizade = get_object_or_404(
        Amizade.objects.filter(status=Amizade.ACEITA).filter(
            Q(solicitante=request.user) | Q(destinatario=request.user)
        ), id=id
    )
    perfil_id = amizade.destinatario_id if amizade.solicitante_id == request.user.id else amizade.solicitante_id
    amizade.delete()
    messages.info(request, 'Amizade removida.')
    return redirect('perfil', id=perfil_id)

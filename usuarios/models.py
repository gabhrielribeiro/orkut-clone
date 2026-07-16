from django.db import models
from django.contrib.auth.models import User

ESTADO_CIVIL = (
    ('ST','Solteiro'),
    ('CS','Casado'),
    ('SP','Divorciado'),
    ('VI','Viúvo'),
    ('NM','Namorando'),
)

SIM_NAO = (
    ('S', 'Sim'),
    ('N', 'Não'),
)

class Perfil(models.Model):
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil')

    # Básico
    foto_perfil = models.ImageField(upload_to='perfil_img/', blank=True, null=True)
    relacionamento = models.CharField(max_length=2, choices=ESTADO_CIVIL, blank=True, null=True)

    # Dados pessoais
    data_nascimento = models.DateField(blank=True, null=True)
    idade = models.IntegerField(blank=True, null=True)

    # Informações sociais
    interesses = models.TextField(blank=True)
    quem_sou_eu = models.TextField(blank=True)
    filhos = models.CharField(max_length=1, choices=SIM_NAO, blank=True, null=True)
    etnia = models.CharField(max_length=50, blank=True)
    humor = models.CharField(max_length=50, blank=True)
    orientacao_sexual = models.CharField(max_length=50, blank=True)
    estilo = models.CharField(max_length=50, blank=True)

    # Hábitos
    fumo = models.CharField(max_length=1, choices=SIM_NAO, blank=True, null=True)
    bebo = models.CharField(max_length=1, choices=SIM_NAO, blank=True, null=True)

    # Vida
    animais = models.CharField(max_length=100, blank=True)
    cidade = models.CharField(max_length=100, blank=True)
    cidade_natal = models.CharField(max_length=100, blank=True)

    # Extras
    pagina_web = models.URLField(blank=True)
    paixoes = models.TextField(blank=True)

   

    def __str__(self):
        return self.usuario.username


class Amizade(models.Model):
    PENDENTE = 'P'
    ACEITA = 'A'
    RECUSADA = 'R'
    STATUS_CHOICES = (
        (PENDENTE, 'Pendente'),
        (ACEITA, 'Aceita'),
        (RECUSADA, 'Recusada'),
    )

    solicitante = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='solicitacoes_enviadas'
    )
    destinatario = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='solicitacoes_recebidas'
    )
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, default=PENDENTE)
    criada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['solicitante', 'destinatario'], name='amizade_unica_por_direcao'
            )
        ]
        ordering = ['-criada_em']

    def __str__(self):
        return f'{self.solicitante} -> {self.destinatario} ({self.get_status_display()})'


class Recado(models.Model):
    autor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recados_enviados')
    destinatario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recados_recebidos')
    mensagem = models.TextField(max_length=500)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-criado_em']

    def __str__(self):
        return f'Recado de {self.autor} para {self.destinatario}'


class Comunidade(models.Model):
    nome = models.CharField(max_length=80)
    imagem = models.ImageField(upload_to='comunidades/', blank=True, null=True)
    descricao = models.TextField(max_length=500, blank=True)
    categoria = models.CharField(max_length=50, blank=True)
    criador = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comunidades_criadas')
    criada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['nome']

    def __str__(self):
        return self.nome


class MembroComunidade(models.Model):
    comunidade = models.ForeignKey(Comunidade, on_delete=models.CASCADE, related_name='membros')
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comunidades_participando')
    entrou_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['comunidade', 'usuario'], name='membro_comunidade_unico')
        ]
        ordering = ['-entrou_em']


class PostagemComunidade(models.Model):
    comunidade = models.ForeignKey(Comunidade, on_delete=models.CASCADE, related_name='postagens')
    autor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='postagens_comunidade')
    titulo = models.CharField(max_length=100)
    mensagem = models.TextField(max_length=1000)
    imagem = models.ImageField(upload_to='postagens_comunidade/', blank=True, null=True)
    criada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-criada_em']

    def __str__(self):
        return self.titulo


class RespostaPostagemComunidade(models.Model):
    postagem = models.ForeignKey(PostagemComunidade, on_delete=models.CASCADE, related_name='respostas')
    autor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='respostas_comunidade')
    mensagem = models.TextField(max_length=1000)
    criada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['criada_em']


class MensagemPrivada(models.Model):
    remetente = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mensagens_enviadas')
    destinatario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mensagens_recebidas')
    mensagem = models.TextField(max_length=1000)
    criada_em = models.DateTimeField(auto_now_add=True)
    lida_em = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ['criada_em']


class Foto(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='fotos')
    imagem = models.ImageField(upload_to='fotos/')
    legenda = models.CharField(max_length=150, blank=True)
    criada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-criada_em']


class VisitaPerfil(models.Model):
    visitante = models.ForeignKey(User, on_delete=models.CASCADE, related_name='perfis_visitados')
    perfil_visitado = models.ForeignKey(User, on_delete=models.CASCADE, related_name='visitas_recebidas')
    visitado_em = models.DateTimeField(auto_now=True)
    visto_em = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ['-visitado_em']
        constraints = [
            models.UniqueConstraint(fields=['visitante', 'perfil_visitado'], name='visita_perfil_unica')
        ]


class Depoimento(models.Model):
    PENDENTE = 'P'
    APROVADO = 'A'
    status = models.CharField(max_length=1, choices=((PENDENTE, 'Pendente'), (APROVADO, 'Aprovado')), default=PENDENTE)
    autor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='depoimentos_enviados')
    destinatario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='depoimentos_recebidos')
    mensagem = models.TextField(max_length=1000)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-criado_em']


class Notificacao(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notificacoes')
    ator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notificacoes_geradas')
    mensagem = models.CharField(max_length=255)
    url = models.CharField(max_length=255, blank=True)
    lida_em = models.DateTimeField(blank=True, null=True)
    criada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-criada_em']

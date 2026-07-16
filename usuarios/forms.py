from django import forms

from .models import Perfil


class PerfilConfiguracaoForm(forms.ModelForm):
    class Meta:
        model = Perfil
        fields = [
            'foto_perfil', 'relacionamento', 'data_nascimento', 'idade',
            'cidade', 'cidade_natal', 'orientacao_sexual', 'interesses',
            'quem_sou_eu', 'filhos', 'etnia', 'humor', 'estilo', 'fumo',
            'bebo', 'animais', 'pagina_web', 'paixoes',
        ]
        widgets = {
            'data_nascimento': forms.DateInput(attrs={'type': 'date'}),
            'idade': forms.NumberInput(attrs={'min': 0, 'max': 130}),
            'interesses': forms.Textarea(attrs={'rows': 3}),
            'quem_sou_eu': forms.Textarea(attrs={'rows': 3}),
            'paixoes': forms.Textarea(attrs={'rows': 3}),
        }
        labels = {
            'foto_perfil': 'Foto do perfil', 'relacionamento': 'Relacionamento',
            'data_nascimento': 'Data de nascimento', 'idade': 'Idade',
            'cidade': 'Cidade onde mora', 'cidade_natal': 'Cidade natal',
            'orientacao_sexual': 'Orientação sexual', 'interesses': 'Interesses',
            'quem_sou_eu': 'Quem sou eu', 'filhos': 'Tem filhos?', 'etnia': 'Etnia',
            'humor': 'Humor', 'estilo': 'Estilo', 'fumo': 'Fuma?', 'bebo': 'Bebe?',
            'animais': 'Animais', 'pagina_web': 'Página web', 'paixoes': 'Paixões',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.required = False
            field.widget.attrs['class'] = 'config-campo'

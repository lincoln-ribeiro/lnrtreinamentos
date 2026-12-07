from django import forms
from django.utils import timezone
from .models import Curso, Participacao

class ParticipacaoForm(forms.ModelForm):
    class Meta:
        model = Participacao
        fields = ["aluno", "curso", "data_conclusao"]
        widgets = {"data_conclusao": forms.DateInput(attrs={"type": "date"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["aluno"].queryset = self.fields["aluno"].queryset.order_by("nome_completo")
        self.fields["curso"].queryset = Curso.objects.filter(ativo=True).order_by("nome")
        self.fields["aluno"].empty_label = "Selecione um aluno"
        self.fields["curso"].empty_label = "Selecione um curso"

    def clean_data_conclusao(self):
        value = self.cleaned_data["data_conclusao"]
        if value > timezone.localdate():
            raise forms.ValidationError("A data de conclusão não pode ser futura.")
        return value

    def clean(self):
        data = super().clean()
        aluno, curso = data.get("aluno"), data.get("curso")
        if aluno and curso and Participacao.objects.filter(aluno=aluno, curso=curso).exists():
            raise forms.ValidationError("Este aluno já possui participação registrada neste curso.")
        return data

import re
from django import forms
from .models import Aluno
from .validators import cpf_validator

class AlunoForm(forms.ModelForm):
    class Meta:
        model = Aluno
        fields = ["nome_completo", "cpf", "email", "telefone"]
        widgets = {
            "nome_completo": forms.TextInput(attrs={"autocomplete": "name", "maxlength": "160"}),
            "cpf": forms.TextInput(attrs={"inputmode": "numeric", "autocomplete": "off", "placeholder": "Somente os 11 dígitos"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
            "telefone": forms.TelInput(attrs={"autocomplete": "tel"}),
        }

    def clean_nome_completo(self):
        name = " ".join(self.cleaned_data["nome_completo"].split())
        if not name:
            raise forms.ValidationError("Informe o nome completo.")
        return name

    def clean_cpf(self):
        cpf = re.sub(r"\D", "", self.cleaned_data["cpf"])
        try:
            cpf_validator(cpf)
        except forms.ValidationError:
            raise forms.ValidationError("Informe um CPF válido com 11 dígitos.")
        query = Aluno.objects.filter(cpf=cpf)
        if self.instance.pk:
            query = query.exclude(pk=self.instance.pk)
        if query.exists():
            raise forms.ValidationError("Já existe um aluno cadastrado com este CPF.")
        return cpf

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        query = Aluno.objects.filter(email__iexact=email)
        if self.instance.pk:
            query = query.exclude(pk=self.instance.pk)
        if query.exists():
            raise forms.ValidationError("Já existe um aluno cadastrado com este e-mail.")
        return email

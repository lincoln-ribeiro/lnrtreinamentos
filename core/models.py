import re
import uuid
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models.functions import Lower
from django.utils import timezone
from .validators import cpf_validator

class Aluno(models.Model):
    nome_completo = models.CharField("Nome completo", max_length=160)
    cpf = models.CharField("CPF", max_length=14, unique=True, validators=[cpf_validator])
    email = models.EmailField("E-mail", max_length=254)
    telefone = models.CharField("Telefone", max_length=30, blank=True)
    data_cadastro = models.DateTimeField("Cadastrado em", auto_now_add=True)

    class Meta:
        ordering = ["nome_completo"]
        constraints = [models.UniqueConstraint(Lower("email"), name="aluno_email_case_insensitive_uniq")]
        verbose_name = "aluno"
        verbose_name_plural = "alunos"

    def clean(self):
        super().clean()
        self.cpf = re.sub(r"\\D", "", self.cpf or "")
        if self.cpf:
            cpf_validator(self.cpf)
        self.email = (self.email or "").strip().lower()

    def __str__(self):
        return self.nome_completo

    def cpf_mascarado(self):
        digits = "".join(ch for ch in self.cpf if ch.isdigit())
        return f"***.***.{digits[6:9]}-{digits[9:11]}" if len(digits) == 11 else "CPF cadastrado"

class Curso(models.Model):
    nome = models.CharField("Nome do curso", max_length=160, unique=True)
    carga_horaria = models.PositiveSmallIntegerField("Carga horária (horas)")
    ativo = models.BooleanField("Ativo", default=True)

    class Meta:
        ordering = ["nome"]
        verbose_name = "curso"
        verbose_name_plural = "cursos"

    def __str__(self):
        status = "" if self.ativo else " (inativo)"
        return f"{self.nome}{status}"

    def clean(self):
        if self.carga_horaria < 1:
            raise ValidationError({"carga_horaria": "A carga horária deve ser maior que zero."})

class Participacao(models.Model):
    aluno = models.ForeignKey(Aluno, on_delete=models.PROTECT, related_name="participacoes", verbose_name="Aluno")
    curso = models.ForeignKey(Curso, on_delete=models.PROTECT, related_name="participacoes", verbose_name="Curso")
    data_conclusao = models.DateField("Data de conclusão")
    criada_em = models.DateTimeField("Registrada em", auto_now_add=True)

    class Meta:
        ordering = ["-data_conclusao", "aluno__nome_completo"]
        constraints = [models.UniqueConstraint(fields=["aluno", "curso"], name="participacao_aluno_curso_uniq")]
        verbose_name = "participação"
        verbose_name_plural = "participações"

    def __str__(self):
        return f"{self.aluno} — {self.curso.nome}"

    def clean(self):
        if self.data_conclusao and self.data_conclusao > timezone.localdate():
            raise ValidationError({"data_conclusao": "A data de conclusão não pode ser futura."})

class Certificado(models.Model):
    participacao = models.OneToOneField(Participacao, on_delete=models.PROTECT, related_name="certificado", verbose_name="Participação")
    codigo = models.CharField("Código", max_length=24, unique=True, editable=False)
    data_emissao = models.DateTimeField("Emitido em", auto_now_add=True)

    class Meta:
        ordering = ["-data_emissao"]
        verbose_name = "certificado"
        verbose_name_plural = "certificados"

    def save(self, *args, **kwargs):
        if not self.codigo:
            self.codigo = f"LNR-{timezone.localdate().year}-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.codigo

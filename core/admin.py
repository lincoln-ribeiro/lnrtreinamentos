from django.contrib import admin
from .models import Aluno, Certificado, Curso, Participacao

@admin.register(Aluno)
class AlunoAdmin(admin.ModelAdmin):
    list_display = ("nome_completo", "email", "telefone", "data_cadastro")
    search_fields = ("nome_completo", "email", "cpf")

@admin.register(Curso)
class CursoAdmin(admin.ModelAdmin):
    list_display = ("nome", "carga_horaria", "ativo")
    list_filter = ("ativo",)
    search_fields = ("nome",)

@admin.register(Participacao)
class ParticipacaoAdmin(admin.ModelAdmin):
    list_display = ("aluno", "curso", "data_conclusao")
    list_filter = ("curso",)
    search_fields = ("aluno__nome_completo", "curso__nome")

@admin.register(Certificado)
class CertificadoAdmin(admin.ModelAdmin):
    list_display = ("codigo", "participacao", "data_emissao")
    search_fields = ("codigo", "participacao__aluno__nome_completo", "participacao__curso__nome")
    readonly_fields = ("codigo", "data_emissao")

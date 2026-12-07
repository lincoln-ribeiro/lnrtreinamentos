from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from ..models import Aluno, Certificado, Curso, Participacao

@login_required
def home(request):
    context = {
        "total_alunos": Aluno.objects.count(),
        "total_cursos": Curso.objects.filter(ativo=True).count(),
        "total_participacoes": Participacao.objects.count(),
        "total_certificados": Certificado.objects.count(),
    }
    return render(request, "core/home.html", context)

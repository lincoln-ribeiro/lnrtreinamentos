from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from ..models import Certificado, Participacao
from ..services import emitir_certificado

@login_required
def certificate_list(request):
    term = request.GET.get("q", "").strip()
    certificates = Certificado.objects.select_related("participacao__aluno", "participacao__curso")
    if term:
        certificates = certificates.filter(
            Q(participacao__aluno__nome_completo__icontains=term)
            | Q(participacao__curso__nome__icontains=term)
            | Q(codigo__icontains=term)
        )
    return render(request, "core/certificates/list.html", {"certificados": certificates, "q": term})

@login_required
def issue_certificate(request, participation_id):
    if request.method != "POST":
        from django.http import HttpResponseNotAllowed
        return HttpResponseNotAllowed(["POST"])
    participacao = get_object_or_404(Participacao, pk=participation_id)
    certificado, criado = emitir_certificado(participacao)
    if criado:
        messages.success(request, "Certificado emitido com sucesso.")
    else:
        messages.info(request, "O certificado existente foi recuperado; não foi criada uma duplicata.")
    return redirect("certificate-detail", pk=certificado.pk)

@login_required
def certificate_detail(request, pk):
    certificado = get_object_or_404(
        Certificado.objects.select_related("participacao__aluno", "participacao__curso"), pk=pk
    )
    return render(request, "core/certificates/detail.html", {"certificado": certificado})

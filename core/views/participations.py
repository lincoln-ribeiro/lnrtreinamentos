from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import FormView
from ..forms_participations import ParticipacaoForm
from ..models import Participacao

class ParticipacaoCreateView(FormView):
    template_name = "core/participations/form.html"
    form_class = ParticipacaoForm

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            from django.contrib.auth.views import redirect_to_login
            return redirect_to_login(request.get_full_path())
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        participacao = form.save()
        messages.success(self.request, "Participação registrada com sucesso.")
        return redirect("participation-result", pk=participacao.pk)

@login_required
def participation_result(request, pk):
    participacao = get_object_or_404(
        Participacao.objects.select_related("aluno", "curso").prefetch_related("certificado"), pk=pk
    )
    return render(request, "core/participations/result.html", {"participacao": participacao})

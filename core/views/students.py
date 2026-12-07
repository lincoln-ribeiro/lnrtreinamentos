from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView, UpdateView
from ..forms_students import AlunoForm
from ..models import Aluno

class AlunoListView(LoginRequiredMixin, ListView):
    model = Aluno
    template_name = "core/students/list.html"
    context_object_name = "alunos"
    paginate_by = 20

    def get_queryset(self):
        qs = Aluno.objects.all()
        term = self.request.GET.get("q", "").strip()
        if term:
            qs = qs.filter(Q(nome_completo__icontains=term) | Q(email__icontains=term))
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["q"] = self.request.GET.get("q", "").strip()
        return context

class AlunoCreateView(LoginRequiredMixin, CreateView):
    model = Aluno
    form_class = AlunoForm
    template_name = "core/students/form.html"
    success_url = reverse_lazy("student-list")

    def form_valid(self, form):
        messages.success(self.request, "Aluno cadastrado com sucesso.")
        return super().form_valid(form)

class AlunoUpdateView(LoginRequiredMixin, UpdateView):
    model = Aluno
    form_class = AlunoForm
    template_name = "core/students/form.html"
    success_url = reverse_lazy("student-list")

    def form_valid(self, form):
        messages.success(self.request, "Dados do aluno atualizados com sucesso.")
        return super().form_valid(form)

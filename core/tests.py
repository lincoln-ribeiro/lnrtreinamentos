from datetime import date, timedelta
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from .forms_participations import ParticipacaoForm
from .forms_students import AlunoForm
from .models import Aluno, Certificado, Curso, Participacao
from .services import emitir_certificado

CPF_VALIDO = "52998224725"

class AlunoTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="leila", password="Senha-forte-123")
        self.client.force_login(self.user)

    def dados_aluno(self, **overrides):
        data = {"nome_completo": "Ana Souza", "cpf": CPF_VALIDO, "email": "ana@example.com", "telefone": "11999990000"}
        data.update(overrides)
        return data

    def test_cadastro_normaliza_cpf_e_email(self):
        form = AlunoForm(self.dados_aluno(cpf="529.982.247-25", email="ANA@Example.com"))
        self.assertTrue(form.is_valid(), form.errors)
        aluno = form.save()
        self.assertEqual(aluno.cpf, CPF_VALIDO)
        self.assertEqual(aluno.email, "ana@example.com")

    def test_cpf_invalido_e_rejeitado(self):
        form = AlunoForm(self.dados_aluno(cpf="11111111111"))
        self.assertFalse(form.is_valid())
        self.assertIn("cpf", form.errors)

    def test_email_duplicado_sem_diferenciar_maiusculas(self):
        Aluno.objects.create(nome_completo="Ana Souza", cpf=CPF_VALIDO, email="ana@example.com")
        form = AlunoForm(self.dados_aluno(cpf="111.444.777-35", email="ANA@example.com"))
        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)

    def test_telas_de_alunos_exigem_login(self):
        self.client.logout()
        response = self.client.get(reverse("student-list"))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('student-list')}")

    def test_busca_por_nome(self):
        Aluno.objects.create(nome_completo="Ana Souza", cpf=CPF_VALIDO, email="ana@example.com")
        response = self.client.get(reverse("student-list"), {"q": "ana"})
        self.assertContains(response, "Ana Souza")

class ParticipacaoECertificadoTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="leila", password="Senha-forte-123")
        self.client.force_login(self.user)
        self.aluno = Aluno.objects.create(nome_completo="Ana Souza", cpf=CPF_VALIDO, email="ana@example.com")
        self.curso = Curso.objects.create(nome="Empreendedorismo Básico", carga_horaria=40)

    def test_formulario_recusa_data_futura(self):
        form = ParticipacaoForm({"aluno": self.aluno.pk, "curso": self.curso.pk, "data_conclusao": (timezone.localdate() + timedelta(days=1)).isoformat()})
        self.assertFalse(form.is_valid())
        self.assertIn("data_conclusao", form.errors)

    def test_formulario_recusa_participacao_duplicada(self):
        Participacao.objects.create(aluno=self.aluno, curso=self.curso, data_conclusao=date(2026, 1, 10))
        form = ParticipacaoForm({"aluno": self.aluno.pk, "curso": self.curso.pk, "data_conclusao": "2026-01-10"})
        self.assertFalse(form.is_valid())
        self.assertTrue(form.non_field_errors())

    def test_fluxo_registra_participacao_emite_e_recupera_certificado(self):
        response = self.client.post(reverse("participation-create"), {
            "aluno": self.aluno.pk, "curso": self.curso.pk, "data_conclusao": "2026-10-10"
        })
        participacao = Participacao.objects.get()
        self.assertRedirects(response, reverse("participation-result", kwargs={"pk": participacao.pk}))
        certificado1, criado1 = emitir_certificado(participacao)
        certificado2, criado2 = emitir_certificado(participacao)
        self.assertTrue(criado1)
        self.assertFalse(criado2)
        self.assertEqual(certificado1.pk, certificado2.pk)
        self.assertEqual(Certificado.objects.count(), 1)

    def test_busca_de_certificado_por_curso(self):
        participacao = Participacao.objects.create(aluno=self.aluno, curso=self.curso, data_conclusao=date(2026, 10, 10))
        emitir_certificado(participacao)
        response = self.client.get(reverse("certificate-list"), {"q": "Empreendedorismo"})
        self.assertContains(response, "Ana Souza")
        self.assertContains(response, "Empreendedorismo Básico")

    def test_curso_inativo_nao_aparece_no_formulario(self):
        self.curso.ativo = False
        self.curso.save()
        form = ParticipacaoForm()
        self.assertFalse(form.fields["curso"].queryset.exists())

    def test_get_nao_emite_certificado(self):
        participacao = Participacao.objects.create(
            aluno=self.aluno,
            curso=self.curso,
            data_conclusao=date(2026, 10, 10),
        )
        response = self.client.get(
            reverse(
                "certificate-issue",
                kwargs={"participation_id": participacao.pk},
            )
        )
        self.assertEqual(response.status_code, 405)
        self.assertFalse(
            Certificado.objects.filter(participacao=participacao).exists()
        )

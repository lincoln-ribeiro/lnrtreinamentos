from django.urls import path
from .views.home import home
from .views.students import AlunoCreateView, AlunoListView, AlunoUpdateView
from .views.participations import ParticipacaoCreateView, participation_result
from .views.certificates import certificate_detail, certificate_list, issue_certificate

urlpatterns = [
    path("", home, name="home"),
    path("alunos/", AlunoListView.as_view(), name="student-list"),
    path("alunos/novo/", AlunoCreateView.as_view(), name="student-create"),
    path("alunos/<int:pk>/editar/", AlunoUpdateView.as_view(), name="student-update"),
    path("participacoes/nova/", ParticipacaoCreateView.as_view(), name="participation-create"),
    path("participacoes/<int:pk>/resultado/", participation_result, name="participation-result"),
    path("certificados/", certificate_list, name="certificate-list"),
    path("certificados/emitir/<int:participation_id>/", issue_certificate, name="certificate-issue"),
    path("certificados/<int:pk>/", certificate_detail, name="certificate-detail"),
]

# Generated for the initial LNR Treinamentos data model.
import django.db.models.deletion
from django.db import migrations, models
from django.db.models.functions import Lower
import core.validators


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name="Aluno",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nome_completo", models.CharField(max_length=160, verbose_name="Nome completo")),
                ("cpf", models.CharField(max_length=14, unique=True, validators=[core.validators.cpf_validator], verbose_name="CPF")),
                ("email", models.EmailField(max_length=254, verbose_name="E-mail")),
                ("telefone", models.CharField(blank=True, max_length=30, verbose_name="Telefone")),
                ("data_cadastro", models.DateTimeField(auto_now_add=True, verbose_name="Cadastrado em")),
            ],
            options={"verbose_name": "aluno", "verbose_name_plural": "alunos", "ordering": ["nome_completo"]},
        ),
        migrations.CreateModel(
            name="Curso",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nome", models.CharField(max_length=160, unique=True, verbose_name="Nome do curso")),
                ("carga_horaria", models.PositiveSmallIntegerField(verbose_name="Carga horária (horas)")),
                ("ativo", models.BooleanField(default=True, verbose_name="Ativo")),
            ],
            options={"verbose_name": "curso", "verbose_name_plural": "cursos", "ordering": ["nome"]},
        ),
        migrations.CreateModel(
            name="Participacao",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("data_conclusao", models.DateField(verbose_name="Data de conclusão")),
                ("criada_em", models.DateTimeField(auto_now_add=True, verbose_name="Registrada em")),
                ("aluno", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="participacoes", to="core.aluno", verbose_name="Aluno")),
                ("curso", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="participacoes", to="core.curso", verbose_name="Curso")),
            ],
            options={"verbose_name": "participação", "verbose_name_plural": "participações", "ordering": ["-data_conclusao", "aluno__nome_completo"]},
        ),
        migrations.CreateModel(
            name="Certificado",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("codigo", models.CharField(editable=False, max_length=24, unique=True, verbose_name="Código")),
                ("data_emissao", models.DateTimeField(auto_now_add=True, verbose_name="Emitido em")),
                ("participacao", models.OneToOneField(on_delete=django.db.models.deletion.PROTECT, related_name="certificado", to="core.participacao", verbose_name="Participação")),
            ],
            options={"verbose_name": "certificado", "verbose_name_plural": "certificados", "ordering": ["-data_emissao"]},
        ),
        migrations.AddConstraint(
            model_name="aluno",
            constraint=models.UniqueConstraint(Lower("email"), name="aluno_email_case_insensitive_uniq"),
        ),
        migrations.AddConstraint(
            model_name="participacao",
            constraint=models.UniqueConstraint(fields=("aluno", "curso"), name="participacao_aluno_curso_uniq"),
        ),
    ]

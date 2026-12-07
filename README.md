# Projeto de Software - LNR Treinamentos

MVP web privado para a administradora da LNR Treinamentos. Centraliza cadastro de alunos, registro de conclusão de cursos e emissão/localização de certificados. O acesso às telas operacionais exige autenticação.

## Escopo implementado

- **RF01–RF03:** cadastrar, buscar e editar alunos; CPF validado e armazenado somente com dígitos; e-mail normalizado e unicidade sem distinção de maiúsculas/minúsculas.
- **RF04:** registrar a conclusão de aluno em curso ativo; data futura e duplicidade aluno–curso são rejeitadas.
- **RF05–RF06:** emitir um código de certificado por participação e recuperar o mesmo registro em segunda via; busca por aluno, curso ou código.
- Cursos são mantidos pela área administrativa do Django, sem tela dedicada no MVP (RF08 permanece fora do escopo).
- O certificado pode ser impresso ou salvo como PDF pelo navegador. Geração de PDF no servidor (RF07) não está incluída nesta versão.

## Requisitos

- Python 3.12 (versão-alvo prevista para a implementação).
- Dependências listadas em `requirements.txt`.
- SQLite é usado localmente por padrão. Para PostgreSQL, defina `DATABASE_URL` antes de iniciar.

## Executar localmente

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:DEBUG = "True"  # somente para desenvolvimento local
$env:SECRET_KEY = "chave-temporaria-local"
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

No macOS/Linux, ative com `source .venv/bin/activate` e defina `export DEBUG=True` e `export SECRET_KEY='chave-temporaria-local'` antes de iniciar. A aplicação não lê `.env` automaticamente.

Abra `http://127.0.0.1:8000/` e entre com o usuário administrador criado. Para registrar participação, cadastre cursos em `/admin/` primeiro.

## Variáveis de ambiente

Copie `.env.example` para o mecanismo de configuração do seu ambiente e defina `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS` e, se necessário, `DATABASE_URL`. O projeto não carrega automaticamente arquivos `.env`; configure as variáveis no terminal ou no serviço de hospedagem. Em produção use `DEBUG=False`, uma chave secreta própria, `ALLOWED_HOSTS` restrito, HTTPS e cookies `SESSION_COOKIE_SECURE=True` e `CSRF_COOKIE_SECURE=True`. Nunca versionar segredos ou dados reais de alunos.

Exemplo de PostgreSQL:

```text
DATABASE_URL=postgresql://usuario:senha@host:5432/lnrtreinamentos
```

## Testes e verificações

```bash
python manage.py check
python manage.py test
```

A suíte automatizada foi escrita para cobrir validação/normalização de CPF e e-mail, autenticação, busca, recusa de datas futuras, prevenção de participação duplicada e emissão idempotente de certificado.

## Cursos e dados de demonstração

Cursos são cadastrados por uma conta com acesso ao Django Admin. Use dados fictícios nos testes e na demonstração acadêmica. Não importe planilhas com dados pessoais sem autorização e sem avaliar a necessidade de cada campo.

## Segurança e limites conhecidos

- O MVP protege telas com login, usa CSRF, validação no servidor, ORM, CSP restrita ao próprio domínio, cookies HttpOnly/SameSite e bloqueio de tentativas com `django-axes` (cinco falhas; período de bloqueio de 15 minutos). A sessão expira após 30 minutos sem atividade.
- Os controles não equivalem a uma auditoria de segurança nem substituem HTTPS, backups, política de acesso e revisão antes de produção.
- A UI foi estruturada com rótulos, foco visível, mensagens textuais e layout responsivo; os critérios de acessibilidade e desempenho ainda precisam de teste com a representante e em ambiente implantado.
- Não há deploy configurado nesta etapa. O banco padrão local SQLite é apenas para desenvolvimento; a atividade prevê PostgreSQL para hospedagem.

## Histórico de desenvolvimento

O repositório mantém commits semânticos em inglês convencional (`feat`, `test`, `docs`, `chore`). Revise cada alteração antes de integrar. Para a auto-revisão acadêmica, abra um Pull Request de uma branch de funcionalidade para `main`, descreva escopo e evidências, confira o diff e registre observações e ajustes antes do merge.

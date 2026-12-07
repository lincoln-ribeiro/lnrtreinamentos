import uuid
from django.db import IntegrityError, transaction
from .models import Certificado, Participacao

def emitir_certificado(participacao: Participacao) -> tuple[Certificado, bool]:
    """Cria um certificado único ou recupera a segunda via já emitida."""
    try:
        with transaction.atomic():
            certificado, criado = Certificado.objects.get_or_create(
                participacao=participacao,
                defaults={"codigo": f"LNR-{participacao.data_conclusao.year}-{uuid.uuid4().hex[:8].upper()}"},
            )
            return certificado, criado
    except IntegrityError:
        # Trata duas solicitações simultâneas para a mesma participação.
        return Certificado.objects.get(participacao=participacao), False

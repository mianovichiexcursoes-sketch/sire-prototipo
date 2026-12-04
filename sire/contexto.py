"""Dados comuns aos templates. EVO-RF-09: ids das excursões favoritas."""

from django.utils.functional import SimpleLazyObject


def favoritos(request):
    usuario = getattr(request, "user", None)

    def carregar():
        if not usuario or not usuario.is_authenticated:
            return frozenset()
        perfil = getattr(usuario, "perfil", None)
        if not perfil or perfil.tipo != "PASSAGEIRO":
            return frozenset()
        return frozenset(usuario.favoritos.values_list("excursao_id", flat=True))

    return {"favoritos_ids": SimpleLazyObject(carregar)}

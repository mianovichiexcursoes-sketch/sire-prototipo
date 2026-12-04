"""EVO-RF-11: cria (ou atualiza) a conta do Administrador que aprova agências.

A senha vem da variável de ambiente SIRE_ADMIN_SENHA e nunca é exibida. Sem a
variável, o comando não faz nada (a publicação continua normalmente).
"""

import os

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Cria a conta de administrador (aprovação de agências) a partir de variáveis de ambiente."

    def handle(self, *args, **options):
        senha = os.environ.get("SIRE_ADMIN_SENHA")
        usuario = os.environ.get("SIRE_ADMIN_USUARIO", "admin_sire")
        if not senha:
            self.stdout.write("Administrador: SIRE_ADMIN_SENHA não definida; nada a fazer.")
            return
        conta, criada = User.objects.get_or_create(username=usuario)
        conta.is_staff = True
        conta.set_password(senha)
        conta.save()
        self.stdout.write(
            self.style.SUCCESS(f"Administrador {'criado' if criada else 'atualizado'}: {usuario}.")
        )

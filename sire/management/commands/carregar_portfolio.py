"""Carrega no catálogo as saídas de dezembro/2026 e janeiro/2027 (portfólio).

Pode ser executado várias vezes: agências, agentes e excursões são localizados
pelo nome/título e nada que já exista é alterado ou apagado. Saídas com data
já passada não são criadas. As fotos vão para o Google Drive pelo mesmo
caminho do envio pela tela (drive_fotos), só quando a excursão ainda não tem
foto e o Drive está configurado. Falha no Drive não interrompe o carregamento.

As senhas dos agentes vêm de SIRE_DEMO_SENHA (a mesma das contas de
demonstração). Sem essa variável, os agentes ficam sem senha utilizável.
Não acrescenta campos, tabelas ou regras.
"""

import json
import os
from datetime import date, time
from decimal import Decimal
from pathlib import Path

from django.contrib.auth.models import User
from django.core.files import File
from django.core.management.base import BaseCommand
from django.db import transaction

from sire import drive_fotos
from sire.views import criar_assentos, garantir_modelos_padrao
from sire.models import (
    Agencia,
    Excursao,
    FotoExcursao,
    PerfilUsuario,
    PontoEmbarque,
    StatusExcursao,
    TipoPerfil,
)

PASTA = Path(__file__).resolve().parents[2] / "portfolio"
DADOS = PASTA / "dez2026_jan2027.json"


class Command(BaseCommand):
    help = "Carrega as excursões de dezembro e janeiro no catálogo (portfólio)."

    def handle(self, *args, **options):
        dados = json.loads(DADOS.read_text(encoding="utf-8"))
        agencias = self._agencias(dados["agencias"])

        criadas = existentes = passadas = ajustadas = mapas = 0
        novas_fotos = 0
        for item in dados["excursoes"]:
            saida = date.fromisoformat(item["saida"])
            if saida < date.today():
                passadas += 1
                continue
            excursao, criada = self._excursao(agencias[item["agencia"]], item, saida)
            criadas += criada
            existentes += not criada
            if not criada and item.get("ajustar"):
                ajustadas += self._ajustar(excursao, item, saida)
            novas_fotos += self._fotos(excursao, item.get("fotos", []))
            if dados.get("mapa_assentos"):
                mapas += self._mapa(excursao)

        self.stdout.write(
            self.style.SUCCESS(
                f"Portfólio: {criadas} excursões criadas, {existentes} já existiam, "
                f"{ajustadas} ajustadas, {passadas} ignoradas por data passada, "
                f"{novas_fotos} fotos enviadas, {mapas} mapas de assentos criados."
            )
        )

    @transaction.atomic
    def _agencias(self, lista):
        senha = os.environ.get("SIRE_DEMO_SENHA", "")
        resultado = {}
        for a in lista:
            agencia, _ = Agencia.objects.get_or_create(nome=a["nome"])
            conta, criada = User.objects.get_or_create(
                username=a["agente"],
                defaults={"first_name": a["agente_nome"], "last_name": "(portfólio)"},
            )
            if criada:
                conta.is_staff = False
                conta.is_superuser = False
                if senha:
                    conta.set_password(senha)
                else:
                    conta.set_unusable_password()
                conta.save()
            PerfilUsuario.objects.get_or_create(
                usuario=conta, defaults={"tipo": TipoPerfil.AGENTE, "agencia": agencia}
            )
            resultado[a["chave"]] = agencia
        return resultado

    @transaction.atomic
    def _excursao(self, agencia, item, saida):
        excursao = Excursao.objects.filter(titulo=item["titulo"], agencia=agencia).first()
        if excursao:
            return excursao, False
        excursao = Excursao(
            titulo=item["titulo"],
            destino=item["destino"],
            tipo_pacote=item.get("tipo") or None,
            descricao=item.get("descricao", ""),
            roteiro=item.get("roteiro", ""),
            inclusos=item.get("inclusos", ""),
            data_saida=saida,
            data_retorno=date.fromisoformat(item["retorno"]) if item.get("retorno") else None,
            valor=Decimal(item["valor"]),
            capacidade=item["capacidade"],
            agencia=agencia,
        )
        excursao.full_clean()
        excursao.save()
        for local, horario in item["embarques"]:
            hora, minuto = (int(p) for p in horario.split(":"))
            PontoEmbarque.objects.create(
                excursao=excursao, local=local, horario=time(hora, minuto)
            )
        # Mesma regra da tela: só publica com dados válidos e embarque.
        if excursao.pode_publicar():
            excursao.status = StatusExcursao.PUBLICADA
            excursao.save(update_fields=["status"])
        return excursao, True

    @transaction.atomic
    def _ajustar(self, excursao, item, saida):
        """Itens com "ajustar": iguala a excursão existente ao arquivo de dados.

        Só age se ainda não houver reservas (não muda o que um passageiro já
        contratou). Fotos em número diferente do previsto são retiradas do
        Drive e do banco, para serem reenviadas na ordem do arquivo.
        Devolve 1 se algo mudou; numa segunda execução não muda nada.
        """
        if excursao.reservas.exists():
            self.stdout.write(self.style.WARNING(
                f"{excursao.titulo}: tem reservas, ajuste não aplicado."))
            return 0
        desejado = {
            "destino": item["destino"],
            "tipo_pacote": item.get("tipo") or None,
            "descricao": item.get("descricao", ""),
            "roteiro": item.get("roteiro", ""),
            "inclusos": item.get("inclusos", ""),
            "data_saida": saida,
            "data_retorno": date.fromisoformat(item["retorno"]) if item.get("retorno") else None,
            "valor": Decimal(item["valor"]),
            "capacidade": item["capacidade"],
        }
        mudou = False
        for campo, valor in desejado.items():
            if getattr(excursao, campo) != valor:
                setattr(excursao, campo, valor)
                mudou = True
        if mudou:
            excursao.full_clean()
            excursao.save()

        embarques = [(local, time(*(int(p) for p in h.split(":")))) for local, h in item["embarques"]]
        atuais = list(excursao.pontos_embarque.order_by("id").values_list("local", "horario"))
        if atuais != embarques:
            excursao.pontos_embarque.all().delete()
            for local, horario in embarques:
                PontoEmbarque.objects.create(excursao=excursao, local=local, horario=horario)
            mudou = True

        fotos = excursao.fotos.all()
        if fotos and len(fotos) != len(item.get("fotos", [])) and drive_fotos.configurado():
            for foto in fotos:
                try:
                    drive_fotos.excluir(foto.drive_id)
                except drive_fotos.FalhaDrive as erro:
                    self.stdout.write(self.style.WARNING(f"Foto antiga não removida do Drive: {erro}"))
                foto.delete()
            mudou = True
        return int(mudou)

    @transaction.atomic
    def _mapa(self, excursao):
        """EVO-RF-04: usa o ônibus de 46 lugares da agência no pacote.

        Cria o mapa só se ainda não há mapa nem vagas ocupadas. Pacotes que já
        tinham mapa (carga anterior) apenas passam a apontar para o modelo.
        """
        garantir_modelos_padrao(excursao.agencia)
        modelo = next(
            (m for m in excursao.agencia.modelos_onibus.all() if m.total == excursao.capacidade),
            None,
        )
        if modelo is None:
            return 0
        if excursao.assentos.exists():
            if excursao.modelo_onibus_id is None and excursao.assentos.count() == modelo.total:
                excursao.modelo_onibus = modelo
                excursao.save(update_fields=["modelo_onibus"])
            return 0
        if excursao.vagas_ocupadas():
            return 0
        criar_assentos(excursao, modelo)
        excursao.modelo_onibus = modelo
        excursao.save(update_fields=["modelo_onibus"])
        return 1

    def _fotos(self, excursao, nomes):
        if not nomes or excursao.fotos.exists() or not drive_fotos.configurado():
            return 0
        enviadas = 0
        for nome in nomes[: drive_fotos.LIMITE_FOTOS]:
            caminho = PASTA / "fotos" / nome
            try:
                with caminho.open("rb") as bruto:
                    jpeg = drive_fotos.preparar_jpeg(File(bruto, name=nome))
                drive_id = drive_fotos.enviar(excursao.id, jpeg)
                FotoExcursao.objects.create(excursao=excursao, drive_id=drive_id)
                enviadas += 1
            except (OSError, ValueError, drive_fotos.FalhaDrive) as erro:
                self.stdout.write(
                    self.style.WARNING(f"Foto {nome} não enviada ({excursao.titulo}): {erro}")
                )
                break
        return enviadas

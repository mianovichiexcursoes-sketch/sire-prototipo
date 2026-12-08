"""Carregador do portfólio: cria, publica, não duplica e não mexe no que existe."""

import json
from datetime import date
from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.test import TestCase, override_settings

from sire import drive_fotos
from sire.management.commands.carregar_portfolio import DADOS
from sire.models import Agencia, Excursao, FotoExcursao, PerfilUsuario, StatusExcursao

ITENS = json.loads(DADOS.read_text(encoding="utf-8"))
DRIVE = dict(
    SIRE_DRIVE_CLIENT_ID="ficticio",
    SIRE_DRIVE_CLIENT_SECRET="ficticio",
    SIRE_DRIVE_REFRESH_TOKEN="ficticio",
)


def rodar():
    saida = StringIO()
    call_command("carregar_portfolio", stdout=saida)
    return saida.getvalue()


class CarregarPortfolio(TestCase):
    def test_tres_agencias_com_agente_e_excursoes_publicadas(self):
        rodar()
        futuras = [i for i in ITENS["excursoes"] if date.fromisoformat(i["saida"]) >= date.today()]
        self.assertEqual(Agencia.objects.count(), 3)
        self.assertEqual(PerfilUsuario.objects.filter(tipo="AGENTE").count(), 3)
        self.assertEqual(Excursao.objects.count(), len(futuras))
        self.assertFalse(Excursao.objects.exclude(status=StatusExcursao.PUBLICADA).exists())
        for excursao in Excursao.objects.all():
            with self.subTest(excursao.titulo):
                self.assertTrue(excursao.pontos_embarque.exists())
                self.assertTrue(excursao.descricao and excursao.inclusos and excursao.roteiro)

    def test_segunda_execucao_nao_duplica_nem_altera(self):
        # Itens marcados "ajustar" têm outra regra, ver AjustePelasArtes.
        # A fixture relativa impede que a passagem do calendário escolha
        # um item diferente e torne esta asserção contraditória.
        from copy import deepcopy
        from datetime import timedelta
        item = deepcopy(next(i for i in ITENS["excursoes"] if not i.get("ajustar")))
        item["saida"] = (date.today() + timedelta(days=30)).isoformat()
        item["retorno"] = (date.today() + timedelta(days=31)).isoformat()
        dados = {**ITENS, "excursoes": [item]}
        with patch("sire.management.commands.carregar_portfolio.DADOS") as arquivo:
            arquivo.read_text.return_value = json.dumps(dados)
            rodar()
            primeira = Excursao.objects.get(titulo=item["titulo"])
            primeira.valor = 1
            primeira.save()
            total = Excursao.objects.count()
            rodar()
            self.assertEqual(Excursao.objects.count(), total)
            primeira.refresh_from_db()
            self.assertEqual(primeira.valor, 1)

    def test_fotos_existem_no_repositorio(self):
        pasta = DADOS.parent / "fotos"
        for item in ITENS["excursoes"]:
            for nome in item["fotos"]:
                with self.subTest(nome):
                    self.assertTrue((pasta / nome).is_file())

    @override_settings(**DRIVE)
    def test_envia_fotos_uma_vez_quando_drive_configurado(self):
        ids = iter(f"id{n}" for n in range(1000))
        with patch.object(drive_fotos, "enviar", side_effect=lambda *_: next(ids)) as enviar:
            rodar()
            esperadas = sum(len(i["fotos"]) for i in ITENS["excursoes"]
                            if date.fromisoformat(i["saida"]) >= date.today())
            self.assertEqual(FotoExcursao.objects.count(), esperadas)
            rodar()
            self.assertEqual(enviar.call_count, esperadas)

    def test_sem_drive_carrega_sem_fotos(self):
        texto = rodar()
        self.assertEqual(FotoExcursao.objects.count(), 0)
        self.assertIn("0 fotos enviadas", texto)


class AjustePelasArtes(TestCase):
    """Itens marcados com "ajustar" igualam a excursão já publicada ao arquivo."""

    def setUp(self):
        rodar()
        self.thome = Excursao.objects.get(titulo__startswith="São Thomé")
        # Simula a versão publicada antes do ajuste (dados da planilha).
        Excursao.objects.filter(pk=self.thome.pk).update(
            valor=399.90, data_saida=date(2026, 12, 5), data_retorno=date(2026, 12, 6))

    def test_ajusta_uma_vez_e_depois_nao_muda(self):
        texto = rodar()
        self.assertIn("1 ajustadas", texto)
        self.thome.refresh_from_db()
        self.assertEqual(str(self.thome.valor), "419.90")
        self.assertEqual(self.thome.data_saida, date(2026, 12, 7))
        self.assertIn("479,90", self.thome.descricao)
        self.assertIn("0 ajustadas", rodar())

    @override_settings(**DRIVE)
    def test_troca_fotos_pela_arte_na_ordem_do_arquivo(self):
        FotoExcursao.objects.create(excursao=self.thome, drive_id="antiga")
        ids = iter(f"novo{n}" for n in range(1000))
        with patch.object(drive_fotos, "excluir") as excluir, \
                patch.object(drive_fotos, "enviar", side_effect=lambda *_: next(ids)):
            rodar()
            excluir.assert_called_once_with("antiga")
            self.assertEqual(self.thome.fotos.count(), 2)
            rodar()
            self.assertEqual(self.thome.fotos.count(), 2)

    def test_nao_ajusta_excursao_com_reserva(self):
        from django.contrib.auth.models import User
        from sire.models import Reserva, TipoPerfil
        conta = User.objects.create(username="passageiro_teste")
        PerfilUsuario.objects.create(usuario=conta, tipo=TipoPerfil.PASSAGEIRO)
        Reserva.objects.create(passageiro=conta, excursao=self.thome,
                               ponto_embarque=self.thome.pontos_embarque.first())
        texto = rodar()
        self.assertIn("ajuste não aplicado", texto)
        self.thome.refresh_from_db()
        self.assertEqual(self.thome.data_saida, date(2026, 12, 5))


class PortfolioComOnibus(TestCase):
    def test_pacotes_usam_o_onibus_de_46_e_mapas_antigos_sao_associados(self):
        rodar()
        for excursao in Excursao.objects.all():
            with self.subTest(excursao.titulo):
                self.assertEqual(excursao.modelo_onibus.nome, "Ônibus 46 lugares")
                self.assertEqual(excursao.assentos.count(), excursao.capacidade)
        # Simula a carga anterior (mapa sem modelo) e confere que a nova carga só associa.
        Excursao.objects.update(modelo_onibus=None)
        assentos = sum(e.assentos.count() for e in Excursao.objects.all())
        self.assertIn("0 mapas de assentos criados", rodar())
        self.assertFalse(Excursao.objects.filter(modelo_onibus=None).exists())
        self.assertEqual(sum(e.assentos.count() for e in Excursao.objects.all()), assentos)

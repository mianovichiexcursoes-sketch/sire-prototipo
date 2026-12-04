"""EVO-RF-04: mapa de poltronas, escolha e trava do assento na reserva."""

import threading
from unittest import skipUnless

from django.core.exceptions import ValidationError
from django.db import IntegrityError, connection, connections, transaction
from django.test import Client, TransactionTestCase

from sire.models import Assento, ModeloOnibus, Reserva, VendaExterna

from .base import (
    viajante,
    AJUSTES,
    SENHA,
    CasoSire,
    criar_agencia,
    criar_agente,
    criar_excursao,
    criar_passageiro,
    dados_excursao,
)


def gerar_mapa(excursao):
    Assento.objects.bulk_create(
        Assento(excursao=excursao, numero=n) for n in range(1, excursao.capacidade + 1)
    )


class MapaDoAgente(CasoSire):
    def setUp(self):
        super().setUp()
        self.agencia = criar_agencia()
        criar_agente("agente", self.agencia)
        self.excursao, self.ponto = criar_excursao(self.agencia, capacidade=8)
        self.url = f"/agente/excursoes/{self.excursao.pk}/assentos/"

    def modelo(self, nome):
        return self.agencia.modelos_onibus.get(nome=nome)

    def test_agente_escolhe_o_onibus_e_a_capacidade_acompanha(self):
        self.entrar("agente")
        self.client.get(self.url)  # primeiro acesso deixa os três modelos prontos
        modelo = self.modelo("Ônibus 42 lugares")
        resposta = self.client.post(
            self.url, {"acao": "gerar", "modelo": modelo.pk}, follow=True
        )
        self.assertContains(resposta, "Ônibus definido")
        self.excursao.refresh_from_db()
        self.assertEqual(self.excursao.capacidade, 42)
        self.assertEqual(self.excursao.modelo_onibus, modelo)
        self.assertEqual(
            list(self.excursao.assentos.values_list("numero", flat=True)), list(range(1, 43))
        )
        self.assertContains(resposta, 'class="poltrona livre"', count=42)

    def test_double_deck_tem_dois_andares(self):
        self.entrar("agente")
        self.client.get(self.url)
        dd = self.modelo("Double Deck (DD)")
        resposta = self.client.post(self.url, {"acao": "gerar", "modelo": dd.pk}, follow=True)
        self.assertContains(resposta, "Andar inferior")
        self.assertContains(resposta, "Andar superior")
        inferior = self.excursao.assentos.filter(andar=1).values_list("numero", flat=True)
        superior = self.excursao.assentos.filter(andar=2).values_list("numero", flat=True)
        self.assertEqual(list(inferior), list(range(1, 13)))
        self.assertEqual(list(superior), list(range(13, 61)))

    def test_nao_cria_mapa_duas_vezes_nem_com_reservas(self):
        self.entrar("agente")
        self.client.get(self.url)
        modelo = self.modelo("Ônibus 46 lugares")
        self.client.post(self.url, {"acao": "gerar", "modelo": modelo.pk})
        resposta = self.client.post(self.url, {"acao": "gerar", "modelo": modelo.pk}, follow=True)
        self.assertContains(resposta, "já tem ônibus")
        self.assertEqual(self.excursao.assentos.count(), 46)

        outra, ponto = criar_excursao(self.agencia, "Outra", capacidade=4)
        Reserva.objects.create(
            passageiro=criar_passageiro("p0"), excursao=outra, ponto_embarque=ponto
        )
        resposta = self.client.post(
            f"/agente/excursoes/{outra.pk}/assentos/",
            {"acao": "gerar", "modelo": modelo.pk}, follow=True,
        )
        self.assertContains(resposta, "já tem reservas ou vendas sem poltrona")
        self.assertFalse(outra.assentos.exists())

    def test_modelo_de_outra_agencia_e_recusado(self):
        outra = criar_agencia("Agência B")
        alheio = ModeloOnibus.objects.create(agencia=outra, nome="Alheio", poltronas_andar_1=10)
        self.entrar("agente")
        self.client.post(self.url, {"acao": "gerar", "modelo": alheio.pk})
        self.assertFalse(self.excursao.assentos.exists())

    def test_outra_agencia_e_passageiro_nao_acessam(self):
        criar_agente("agente_b", criar_agencia("Agência B"))
        criar_passageiro("passageiro")
        self.entrar("agente_b")
        self.assertEqual(self.client.post(self.url, {"acao": "remover"}).status_code, 404)
        self.client.logout()
        self.entrar("passageiro")
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.assertFalse(self.excursao.assentos.exists())

    def test_remover_mapa_so_sem_assento_escolhido(self):
        gerar_mapa(self.excursao)
        Reserva.objects.create(
            passageiro=criar_passageiro("p1"), excursao=self.excursao,
            ponto_embarque=self.ponto, assento=self.excursao.assentos.first(),
        )
        self.entrar("agente")
        resposta = self.client.post(self.url, {"acao": "remover"}, follow=True)
        self.assertContains(resposta, "não pode ser removido")
        self.assertEqual(self.excursao.assentos.count(), 8)

    def test_venda_externa_tambem_impede_remover_mapa(self):
        gerar_mapa(self.excursao)
        VendaExterna.objects.create(
            excursao=self.excursao, nome_passageiro="Cliente fictício",
            assento=self.excursao.assentos.first(),
        )
        self.entrar("agente")
        resposta = self.client.post(self.url, {"acao": "remover"}, follow=True)
        self.assertContains(resposta, "não pode ser removido")
        self.assertEqual(self.excursao.assentos.count(), 8)

    def test_capacidade_nao_muda_com_mapa(self):
        gerar_mapa(self.excursao)
        self.entrar("agente")
        resposta = self.client.post(
            f"/agente/excursoes/{self.excursao.pk}/editar/", dados_excursao(capacidade="10")
        )
        self.assertContains(resposta, "Remova o mapa antes de mudar a capacidade")
        self.excursao.refresh_from_db()
        self.assertEqual(self.excursao.capacidade, 8)


class EscolhaNaReserva(CasoSire):
    def setUp(self):
        super().setUp()
        agencia = criar_agencia()
        self.excursao, self.ponto = criar_excursao(agencia, capacidade=4)
        gerar_mapa(self.excursao)
        self.p1 = criar_passageiro("p1")
        self.p2 = criar_passageiro("p2")
        self.url = f"/excursao/{self.excursao.pk}/reservar/"
        self.poltrona3 = self.excursao.assentos.get(numero=3)

    def test_sem_mapa_a_reserva_continua_igual(self):
        sem_mapa, ponto = criar_excursao(criar_agencia("Agência C"), "Sem mapa", 2)
        self.entrar("p1")
        pagina = self.client.get(f"/excursao/{sem_mapa.pk}/reservar/").content.decode()
        self.assertNotIn('name="assento"', pagina)
        self.client.post(f"/excursao/{sem_mapa.pk}/reservar/", {**viajante(), "ponto_embarque": ponto.pk})
        self.assertIsNone(Reserva.objects.get(excursao=sem_mapa).assento)

    def test_passageiro_escolhe_e_trava_a_poltrona(self):
        self.entrar("p1")
        pagina = self.client.get(self.url)
        self.assertContains(pagina, 'name="assento"', count=4)
        resposta = self.client.post(
            self.url, {**viajante(), "ponto_embarque": self.ponto.pk, "assento": self.poltrona3.pk}, follow=True
        )
        self.assertContains(resposta, "Poltrona 03")
        self.assertEqual(Reserva.objects.get(passageiro=self.p1).assento, self.poltrona3)

        self.client.logout()
        self.entrar("p2")
        pagina = self.client.get(self.url).content.decode()
        self.assertEqual(pagina.count('name="assento"'), 3)
        self.assertIn("poltrona ocupada", pagina)
        resposta = self.client.post(
            self.url, {**viajante(), "ponto_embarque": self.ponto.pk, "assento": self.poltrona3.pk}
        )
        self.assertContains(resposta, "não está mais livre")
        self.assertEqual(Reserva.objects.filter(excursao=self.excursao).count(), 1)

    def test_assento_obrigatorio_quando_ha_mapa(self):
        self.entrar("p1")
        resposta = self.client.post(self.url, {**viajante(), "ponto_embarque": self.ponto.pk})
        self.assertContains(resposta, "Escolha um assento no mapa")
        self.assertFalse(Reserva.objects.exists())

    def test_assento_de_outra_excursao_e_recusado(self):
        outra, _ = criar_excursao(criar_agencia("Agência D"), "Outra", 2)
        gerar_mapa(outra)
        alheia = outra.assentos.first()
        self.entrar("p1")
        resposta = self.client.post(
            self.url, {**viajante(), "ponto_embarque": self.ponto.pk, "assento": alheia.pk}
        )
        self.assertEqual(resposta.status_code, 200)
        self.assertFalse(Reserva.objects.exists())

    def test_modelo_recusa_poltrona_ja_ocupada(self):
        Reserva.objects.create(
            passageiro=self.p1, excursao=self.excursao, ponto_embarque=self.ponto,
            assento=self.poltrona3,
        )
        segunda = Reserva(
            passageiro=self.p2, excursao=self.excursao, ponto_embarque=self.ponto,
            assento=self.poltrona3,
        )
        with self.assertRaises(ValidationError):
            segunda.full_clean()
        with self.assertRaises(IntegrityError), transaction.atomic():
            segunda.save()

    def test_agente_ve_a_poltrona_na_lista(self):
        agente = criar_agente("agente", self.excursao.agencia)
        Reserva.objects.create(
            passageiro=self.p1, excursao=self.excursao, ponto_embarque=self.ponto,
            assento=self.poltrona3,
        )
        self.entrar(agente.username)
        for rota in ("passageiros", "reservas"):
            with self.subTest(rota):
                resposta = self.client.get(f"/agente/excursoes/{self.excursao.pk}/{rota}/")
                self.assertContains(resposta, "Poltrona 03")


@skipUnless(connection.vendor == "postgresql", "exige PostgreSQL (bloqueio de linha)")
@AJUSTES
class MesmaPoltronaAoMesmoTempo(TransactionTestCase):
    def test_so_um_de_cinco_leva_a_mesma_poltrona(self):
        agencia = criar_agencia()
        excursao, ponto = criar_excursao(agencia, capacidade=10)
        gerar_mapa(excursao)
        alvo = excursao.assentos.get(numero=1)
        passageiros = [criar_passageiro(f"p{i}") for i in range(5)]
        barreira = threading.Barrier(len(passageiros))
        respostas = [None] * len(passageiros)

        def tentar(indice, passageiro):
            cliente = Client()
            cliente.login(username=passageiro.username, password=SENHA)
            try:
                barreira.wait()
                respostas[indice] = cliente.post(
                    f"/excursao/{excursao.pk}/reservar/",
                    {**viajante(), "ponto_embarque": ponto.pk, "assento": alvo.pk},
                )
            finally:
                connections.close_all()

        tarefas = [threading.Thread(target=tentar, args=(i, p)) for i, p in enumerate(passageiros)]
        for tarefa in tarefas:
            tarefa.start()
        for tarefa in tarefas:
            tarefa.join()
        self.assertEqual(Reserva.objects.filter(assento=alvo).count(), 1)
        self.assertEqual(sum(r.status_code == 302 for r in respostas), 1)

"""Cadastros do agente: ônibus, locais de embarque, vendas externas e regra do agente.

EVO-RF-05 (modelos de ônibus), EVO-RF-06 (locais de embarque), EVO-RF-07 (vendas
externas) e RN do agente que só visualiza. Somente dados fictícios.
"""

from sire.models import LocalEmbarque, ModeloOnibus, PontoEmbarque, Reserva, VendaExterna
from sire.views import criar_assentos, garantir_modelos_padrao

from .base import CasoSire, criar_agencia, criar_agente, criar_excursao, criar_passageiro, viajante


class ModelosDeOnibus(CasoSire):
    def setUp(self):
        super().setUp()
        self.agencia = criar_agencia()
        criar_agente("agente", self.agencia)

    def test_primeiro_acesso_traz_tres_modelos_editaveis(self):
        self.entrar("agente")
        resposta = self.client.get("/agente/onibus/")
        self.assertContains(resposta, "Ônibus 46 lugares")
        self.assertContains(resposta, "Ônibus 42 lugares")
        self.assertContains(resposta, "Double Deck (DD)")
        dd = self.agencia.modelos_onibus.get(nome="Double Deck (DD)")
        self.assertTrue(dd.dois_andares)
        self.assertEqual(dd.total, 60)

        resposta = self.client.post(
            f"/agente/onibus/{dd.pk}/",
            {"nome": "Double Deck (DD)", "poltronas_andar_1": 14, "poltronas_andar_2": 50},
            follow=True,
        )
        self.assertContains(resposta, "Modelo de ônibus salvo")
        dd.refresh_from_db()
        self.assertEqual(dd.total, 64)

    def test_cadastra_modelo_novo_e_recusa_nome_repetido_e_excesso(self):
        self.entrar("agente")
        self.client.post(
            "/agente/onibus/", {"nome": "Micro 28", "poltronas_andar_1": 28, "poltronas_andar_2": 0}
        )
        self.assertTrue(self.agencia.modelos_onibus.filter(nome="Micro 28").exists())
        resposta = self.client.post(
            "/agente/onibus/", {"nome": "Micro 28", "poltronas_andar_1": 20, "poltronas_andar_2": 0}
        )
        self.assertEqual(self.agencia.modelos_onibus.filter(nome="Micro 28").count(), 1)
        self.assertEqual(resposta.status_code, 200)
        self.client.post(
            "/agente/onibus/", {"nome": "Gigante", "poltronas_andar_1": 60, "poltronas_andar_2": 60}
        )
        self.assertFalse(self.agencia.modelos_onibus.filter(nome="Gigante").exists())

    def test_alterar_modelo_nao_muda_pacote_que_ja_usa(self):
        garantir_modelos_padrao(self.agencia)
        modelo = self.agencia.modelos_onibus.get(nome="Ônibus 42 lugares")
        excursao, _ = criar_excursao(self.agencia, capacidade=42)
        criar_assentos(excursao, modelo)
        self.entrar("agente")
        self.client.post(
            f"/agente/onibus/{modelo.pk}/",
            {"nome": "Ônibus 42 lugares", "poltronas_andar_1": 40, "poltronas_andar_2": 0},
        )
        self.assertEqual(excursao.assentos.count(), 42)

    def test_cada_agencia_ve_so_os_seus(self):
        outra = criar_agencia("Agência B")
        alheio = ModeloOnibus.objects.create(agencia=outra, nome="Alheio", poltronas_andar_1=10)
        self.entrar("agente")
        self.assertNotContains(self.client.get("/agente/onibus/"), "Alheio")
        self.assertEqual(self.client.get(f"/agente/onibus/{alheio.pk}/").status_code, 404)
        self.client.post(f"/agente/onibus/{alheio.pk}/", {"acao": "excluir"})
        self.assertTrue(ModeloOnibus.objects.filter(pk=alheio.pk).exists())


class LocaisDeEmbarque(CasoSire):
    def setUp(self):
        super().setUp()
        self.agencia = criar_agencia()
        criar_agente("agente", self.agencia)
        self.excursao, _ = criar_excursao(self.agencia, embarque=False, publicada=False)

    def url_do_ponto(self):
        from django.urls import reverse

        return reverse("sire:cadastrar_ponto_embarque", args=[self.excursao.pk])

    def test_local_do_cadastro_com_horario_no_pacote(self):
        local = LocalEmbarque.objects.create(
            agencia=self.agencia, nome="Rodoviária fictícia", referencia="Plataforma 3"
        )
        self.entrar("agente")
        self.client.post(self.url_do_ponto(), {"local_salvo": local.pk, "horario": "05:30"})
        ponto = PontoEmbarque.objects.get(excursao=self.excursao)
        self.assertEqual(ponto.local, "Rodoviária fictícia — Plataforma 3")
        self.assertEqual(ponto.horario.strftime("%H:%M"), "05:30")

    def test_local_digitado_pode_ir_para_o_cadastro(self):
        self.entrar("agente")
        self.client.post(
            self.url_do_ponto(),
            {"local": "Praça fictícia", "salvar_no_cadastro": "on", "horario": "06:00"},
        )
        self.assertTrue(self.agencia.locais_embarque.filter(nome="Praça fictícia").exists())
        self.client.post(self.url_do_ponto(), {"local": "Posto fictício", "horario": "06:30"})
        self.assertFalse(self.agencia.locais_embarque.filter(nome="Posto fictício").exists())
        self.assertEqual(self.excursao.pontos_embarque.count(), 2)

    def test_sem_local_e_recusado(self):
        self.entrar("agente")
        resposta = self.client.post(self.url_do_ponto(), {"horario": "06:00"})
        self.assertEqual(resposta.status_code, 200)
        self.assertFalse(self.excursao.pontos_embarque.exists())

    def test_cadastro_e_exclusao_de_local(self):
        self.entrar("agente")
        self.client.post("/agente/embarques/", {"nome": "Terminal fictício", "referencia": ""})
        local = self.agencia.locais_embarque.get(nome="Terminal fictício")
        resposta = self.client.get(self.url_do_ponto())
        self.assertContains(resposta, "Terminal fictício")
        self.client.post(f"/agente/embarques/{local.pk}/excluir/", {"acao": "excluir"})
        self.assertFalse(LocalEmbarque.objects.filter(pk=local.pk).exists())

    def test_local_de_outra_agencia_nao_aparece_nem_e_excluido(self):
        alheio = LocalEmbarque.objects.create(agencia=criar_agencia("Agência B"), nome="Alheio")
        self.entrar("agente")
        self.assertNotContains(self.client.get(self.url_do_ponto()), "Alheio")
        self.client.post(f"/agente/embarques/{alheio.pk}/excluir/", {"acao": "excluir"})
        self.assertTrue(LocalEmbarque.objects.filter(pk=alheio.pk).exists())


class VendasExternas(CasoSire):
    def setUp(self):
        super().setUp()
        self.agencia = criar_agencia()
        criar_agente("agente", self.agencia)
        self.excursao, self.ponto = criar_excursao(self.agencia, capacidade=2)
        self.url = f"/agente/excursoes/{self.excursao.pk}/vendas-externas/"

    def com_mapa(self):
        garantir_modelos_padrao(self.agencia)
        modelo = ModeloOnibus.objects.create(
            agencia=self.agencia, nome="Teste 4", poltronas_andar_1=4
        )
        self.excursao.capacidade = 4
        self.excursao.save()
        criar_assentos(self.excursao, modelo)

    def test_venda_externa_ocupa_vaga_e_libera_ao_remover(self):
        self.entrar("agente")
        self.client.post(
            self.url,
            {"nome_passageiro": "Cliente fictício", "observacao": "Balcão", "ponto_embarque": self.ponto.pk},
        )
        self.assertEqual(self.excursao.calcular_disponibilidade(), 1)
        resposta = self.client.get(f"/agente/excursoes/{self.excursao.pk}/passageiros/")
        self.assertContains(resposta, "Cliente fictício")
        self.assertContains(resposta, "Venda externa")

        venda = VendaExterna.objects.get()
        self.client.post(f"{self.url}{venda.pk}/liberar/", {"acao": "liberar"})
        self.assertEqual(self.excursao.calcular_disponibilidade(), 2)

    def test_vagas_externas_esgotam_a_reserva_online(self):
        for n in range(2):
            VendaExterna.objects.create(excursao=self.excursao, nome_passageiro=f"Externo {n}")
        criar_passageiro("p1")
        self.entrar("p1")
        resposta = self.client.post(
            f"/excursao/{self.excursao.pk}/reservar/", {**viajante(), "ponto_embarque": self.ponto.pk}
        )
        self.assertContains(resposta, "Não há vagas disponíveis")
        self.assertFalse(Reserva.objects.exists())

    def test_poltrona_vendida_fora_fica_travada_para_o_passageiro(self):
        self.com_mapa()
        poltrona = self.excursao.assentos.get(numero=2)
        self.entrar("agente")
        self.client.post(self.url, {"nome_passageiro": "Cliente fictício", "assento": poltrona.pk})
        self.assertEqual(VendaExterna.objects.get().assento, poltrona)
        self.client.logout()

        criar_passageiro("p1")
        self.entrar("p1")
        url = f"/excursao/{self.excursao.pk}/reservar/"
        pagina = self.client.get(url).content.decode()
        self.assertEqual(pagina.count('name="assento"'), 3)
        self.assertNotIn("Cliente fictício", pagina)  # nome só aparece para o agente
        resposta = self.client.post(url, {**viajante(), "ponto_embarque": self.ponto.pk, "assento": poltrona.pk})
        self.assertEqual(resposta.status_code, 200)
        self.assertFalse(Reserva.objects.exists())

    def test_com_mapa_a_poltrona_e_obrigatoria_e_nao_repete(self):
        self.com_mapa()
        poltrona = self.excursao.assentos.get(numero=1)
        Reserva.objects.create(
            passageiro=criar_passageiro("p1"), excursao=self.excursao,
            ponto_embarque=self.ponto, assento=poltrona,
        )
        self.entrar("agente")
        self.client.post(self.url, {"nome_passageiro": "Sem poltrona"})
        self.client.post(self.url, {"nome_passageiro": "Repetida", "assento": poltrona.pk})
        self.assertFalse(VendaExterna.objects.exists())

    def test_outra_agencia_e_passageiro_nao_registram(self):
        criar_agente("agente_b", criar_agencia("Agência B"))
        criar_passageiro("p1")
        self.entrar("agente_b")
        self.assertEqual(self.client.post(self.url, {"nome_passageiro": "X"}).status_code, 404)
        self.client.logout()
        self.entrar("p1")
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.assertFalse(VendaExterna.objects.exists())


class AgenteSoVisualiza(CasoSire):
    def test_agente_ve_o_pacote_mas_nao_reserva(self):
        agencia = criar_agencia()
        criar_agente("agente", agencia)
        excursao, ponto = criar_excursao(agencia)
        self.entrar("agente")
        pagina = self.client.get(f"/excursao/{excursao.pk}/")
        self.assertContains(pagina, "só é possível visualizar")
        self.assertNotContains(pagina, "Selecionar embarque e reservar")
        resposta = self.client.post(
            f"/excursao/{excursao.pk}/reservar/", {**viajante(), "ponto_embarque": ponto.pk}
        )
        self.assertEqual(resposta.status_code, 403)
        self.assertFalse(Reserva.objects.exists())

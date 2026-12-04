from django.urls import reverse
from sire.models import Reserva
from .base import CasoSire, criar_agencia, criar_agente, criar_passageiro, criar_excursao


class TestReservasRecentes(CasoSire):
    def setUp(self):
        super().setUp()
        a = criar_agencia("Agência própria")
        b = criar_agencia("Agência alheia")
        self.agente = criar_agente("agente_painel", a)
        self.passageiro = criar_passageiro("passageiro_painel")
        self.e1, self.p1 = criar_excursao(a, "Viagem A", capacidade=50)
        self.e2, self.p2 = criar_excursao(a, "Viagem B")
        self.e3, self.p3 = criar_excursao(b, "Viagem privada de outra agência")
        self.r1 = Reserva.objects.create(passageiro=self.passageiro, excursao=self.e1, ponto_embarque=self.p1)
        self.r2 = Reserva.objects.create(passageiro=self.passageiro, excursao=self.e2, ponto_embarque=self.p2)
        self.r3 = Reserva.objects.create(passageiro=self.passageiro, excursao=self.e3, ponto_embarque=self.p3)
        self.url = reverse("sire:reservas_recentes_agencia")

    def test_visitante_precisa_login(self):
        self.assertEqual(self.client.get(self.url).status_code, 302)

    def test_passageiro_nao_autorizado(self):
        self.client.force_login(self.passageiro)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.assertNotContains(self.client.get(reverse("sire:minha_conta")), self.url)

    def test_ordem_e_isolamento(self):
        self.client.force_login(self.agente)
        resposta = self.client.get(self.url)
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(list(resposta.context["pagina"]), [self.r2, self.r1])
        self.assertNotContains(resposta, self.e3.titulo)
        self.assertContains(resposta, self.e1.titulo)
        self.assertContains(resposta, self.e2.titulo)

    def test_filtro_por_viagem(self):
        self.client.force_login(self.agente)
        resposta = self.client.get(self.url, {"excursao": self.e1.pk})
        self.assertEqual(list(resposta.context["pagina"]), [self.r1])
        self.assertEqual(resposta.context["excursao_id"], self.e1.pk)

    def test_filtro_alheio_ou_invalido(self):
        self.client.force_login(self.agente)
        for valor in [self.e3.pk, "invalido", 999999999]:
            with self.subTest(valor=valor):
                resposta = self.client.get(self.url, {"excursao": valor})
                self.assertEqual(resposta.status_code, 200)
                self.assertFalse(resposta.context["filtro"].is_valid())
                self.assertEqual(list(resposta.context["pagina"]), [])
                self.assertNotContains(resposta, self.e3.titulo)

    def test_links_na_conta_e_area_agente(self):
        self.client.force_login(self.agente)
        self.assertContains(self.client.get(reverse("sire:minha_conta")), self.url)
        self.assertContains(self.client.get(reverse("sire:agente_excursoes")), self.url)

    def test_paginacao_preserva_filtro(self):
        self.client.force_login(self.agente)
        for _ in range(20):
            Reserva.objects.create(passageiro=self.passageiro, excursao=self.e1, ponto_embarque=self.p1)
        resposta = self.client.get(self.url, {"excursao": self.e1.pk, "page": 2})
        self.assertEqual(resposta.context["pagina"].paginator.count, 21)
        self.assertEqual(list(resposta.context["pagina"]), [self.r1])
        self.assertContains(resposta, "Página 2 de 2")

    def test_estado_vazio(self):
        self.client.force_login(self.agente)
        e, _ = criar_excursao(self.e1.agencia, "Sem reservas")
        resposta = self.client.get(self.url, {"excursao": e.pk})
        self.assertContains(resposta, "Nenhuma reserva encontrada.")

from datetime import time
from django.urls import reverse
from sire.models import Assento, PontoEmbarque, Reserva, StatusReserva, SolicitacaoReserva
from .base import CasoSire, criar_agencia, criar_agente, criar_passageiro, criar_excursao


class TestFluxoReserva(CasoSire):
    def setUp(self):
        super().setUp()
        self.a = criar_agencia("A")
        self.agente = criar_agente("agente_fluxo", self.a)
        self.outro = criar_agente("agente_alheio", criar_agencia("B"))
        self.p = criar_passageiro("p_fluxo")
        self.outro_p = criar_passageiro("p_alheio")
        self.e, self.emb = criar_excursao(self.a, capacidade=1)
        self.emb2 = PontoEmbarque.objects.create(excursao=self.e, local="Outro embarque", horario=time(9))
        self.assento = Assento.objects.create(excursao=self.e, numero=1)
        self.client.force_login(self.p)
        r = self.client.post(reverse("sire:realizar_reserva", args=[self.e.pk]), {"ponto_embarque":self.emb.pk,"assento":self.assento.pk})
        self.assertEqual(r.status_code,302)
        self.r = Reserva.objects.get()
        self.decidir = reverse("sire:decidir_reserva", args=[self.r.pk])
        self.solicitar = reverse("sire:solicitar_reserva", args=[self.r.pk])

    def confirmar(self):
        self.client.force_login(self.agente)
        self.client.post(self.decidir, {"acao":"aprovar"})
        self.r.refresh_from_db()
        self.assertEqual(self.r.status, StatusReserva.CONFIRMADA)
        self.client.force_login(self.p)

    def test_pendente_ocupa_vaga(self):
        self.assertEqual(self.r.status, StatusReserva.PENDENTE)
        self.assertEqual(self.e.calcular_disponibilidade(),0)
        self.assertContains(self.client.get(reverse("sire:minhas_reservas")), "Aguardando aprovação")

    def test_aprovar_e_isolamento(self):
        self.client.force_login(self.outro)
        self.assertEqual(self.client.post(self.decidir, {"acao":"aprovar"}).status_code,404)
        self.confirmar()
        self.assertEqual(self.e.calcular_disponibilidade(),0)

    def test_recusa_libera_assento(self):
        self.client.force_login(self.agente)
        self.client.post(self.decidir, {"acao":"recusar","motivo":"Dados incorretos"})
        self.r.refresh_from_db()
        self.assertEqual(self.r.status, StatusReserva.RECUSADA)
        self.assertIsNone(self.r.assento_id)
        self.assertEqual(self.r.assento_liberado,1)
        self.assertEqual(self.e.calcular_disponibilidade(),1)

    def test_retirar_pedido(self):
        self.client.post(self.solicitar, {"acao":"retirar"})
        self.r.refresh_from_db()
        self.assertEqual(self.r.status, StatusReserva.CANCELADA)
        self.assertEqual(self.e.calcular_disponibilidade(),1)

    def test_cancelamento_confirmado(self):
        self.confirmar()
        self.client.post(self.solicitar, {"acao":"CANCELAMENTO","motivo":"Imprevisto"})
        pedido = self.r.solicitacoes.get()
        self.assertEqual(self.e.calcular_disponibilidade(),0)
        self.client.force_login(self.agente)
        self.client.post(reverse("sire:decidir_solicitacao", args=[self.r.pk,pedido.pk]),{"acao":"aprovar"})
        self.r.refresh_from_db()
        pedido.refresh_from_db()
        self.assertEqual(pedido.estado,"ACEITA")
        self.assertEqual(self.r.status,StatusReserva.CANCELADA)
        self.assertIsNone(self.r.assento_id)
        self.assertEqual(self.e.calcular_disponibilidade(),1)

    def test_alterar_embarque(self):
        self.confirmar()
        self.client.post(self.solicitar, {"acao":"ALTERACAO","motivo":"Mais perto","embarque":self.emb2.pk})
        pedido = self.r.solicitacoes.get()
        self.client.force_login(self.agente)
        self.client.post(reverse("sire:decidir_solicitacao", args=[self.r.pk,pedido.pk]),{"acao":"aprovar"})
        self.r.refresh_from_db()
        self.assertEqual(self.r.ponto_embarque_id,self.emb2.pk)
        self.assertEqual(self.r.assento_id,self.assento.pk)

    def test_pedido_duplicado_e_retirada(self):
        self.confirmar()
        for _ in range(2):
            self.client.post(self.solicitar, {"acao":"CANCELAMENTO","motivo":"Imprevisto"})
        self.assertEqual(self.r.solicitacoes.count(),1)
        self.client.post(self.solicitar, {"acao":"retirar_solicitacao"})
        self.assertEqual(self.r.solicitacoes.get().estado,"RETIRADA")
        self.r.refresh_from_db()
        self.assertEqual(self.r.status,StatusReserva.CONFIRMADA)

    def test_outro_passageiro_e_get_bloqueados(self):
        self.client.force_login(self.outro_p)
        self.assertEqual(self.client.get(reverse("sire:detalhe_reserva",args=[self.r.pk])).status_code,404)
        self.assertEqual(self.client.post(self.solicitar,{"acao":"retirar"}).status_code,404)
        self.assertEqual(self.client.get(self.solicitar).status_code,405)

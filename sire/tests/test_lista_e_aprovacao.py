"""EVO-RF-10 (lista ANTT/ARTESP) e EVO-RF-11 (aprovação de agências). Dados fictícios."""

from datetime import date, timedelta

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile

from sire.models import (
    Agencia,
    ComprovanteAgencia,
    Excursao,
    Reserva,
    SituacaoComprovante,
    StatusAgencia,
    StatusExcursao,
    VendaExterna,
)

from .base import (
    SENHA,
    CasoSire,
    criar_agencia,
    criar_agente,
    criar_excursao,
    criar_passageiro,
    dados_excursao,
    gerar_cpf,
    viajante,
)

PDF = b"%PDF-1.4\n% arquivo de teste ficticio\n"
CNPJ_TESTE = "11.222.333/0001-81"  # dígitos válidos, número de exemplo


def pdf(nome="documento.pdf"):
    return SimpleUploadedFile(nome, PDF, content_type="application/pdf")


class ListaOficial(CasoSire):
    def setUp(self):
        super().setUp()
        self.agencia = criar_agencia()
        criar_agente("agente", self.agencia)
        self.excursao, self.ponto = criar_excursao(self.agencia, capacidade=5)
        self.url = f"/agente/excursoes/{self.excursao.pk}/lista-oficial/"
        self.p1 = criar_passageiro("p1")

    def reservar(self, numero):
        self.client.force_login(self.p1)
        self.client.post(
            f"/excursao/{self.excursao.pk}/reservar/",
            {**viajante(numero), "ponto_embarque": self.ponto.pk},
        )
        self.client.logout()

    def test_lista_mostra_documentos_e_marca_pendencias(self):
        self.reservar(1)
        Reserva.objects.create(  # reserva antiga, sem dados do viajante
            passageiro=criar_passageiro("p2"), excursao=self.excursao, ponto_embarque=self.ponto
        )
        VendaExterna.objects.create(excursao=self.excursao, nome_passageiro="Balcao")
        self.entrar("agente")
        resposta = self.client.get(self.url)
        self.assertContains(resposta, "Viajante Fictício 1")
        self.assertContains(resposta, "SSP/SP")
        self.assertContains(resposta, "(comprador)")
        self.assertContains(resposta, "2 passageiros com dados pendentes")
        self.assertContains(resposta, "Falta: nome completo, nascimento, RG com órgão emissor ou CPF")
        self.assertNotContains(resposta, "Registrar comprovação")

    def test_csv_abre_no_excel(self):
        self.reservar(2)
        self.entrar("agente")
        resposta = self.client.get(f"/agente/excursoes/{self.excursao.pk}/lista-oficial.csv")
        texto = resposta.content.decode("utf-8")
        self.assertTrue(texto.startswith("﻿"))
        self.assertIn("Nome completo;Nascimento;RG;Órgão emissor;CPF", texto)
        self.assertIn("Viajante Fictício 2;20/05/1990;990000002;SSP/SP", texto)
        self.assertIn("attachment", resposta["Content-Disposition"])

    def test_comprovacao_fica_desatualizada_quando_a_lista_muda(self):
        self.reservar(3)
        self.entrar("agente")
        resposta = self.client.post(
            self.url, {"orgao": "ARTESP", "numero": "PROTOCOLO-TESTE-1", "arquivo": pdf()},
            follow=True,
        )
        self.assertContains(resposta, "Comprovação em dia")
        self.client.logout()
        self.reservar(4)
        self.entrar("agente")
        resposta = self.client.get(self.url)
        self.assertContains(resposta, "A lista mudou depois da comprovação")
        self.assertContains(resposta, "Reenviar comprovação")
        self.client.post(self.url, {"orgao": "ARTESP", "numero": "PROTOCOLO-TESTE-2", "arquivo": pdf()})
        self.assertContains(self.client.get(self.url), "Comprovação em dia")
        baixar = self.client.get(f"/agente/excursoes/{self.excursao.pk}/comprovacao/")
        self.assertEqual(baixar.content, PDF)
        self.assertEqual(baixar["X-Content-Type-Options"], "nosniff")

    def test_arquivo_que_nao_e_pdf_ou_imagem_e_recusado(self):
        self.reservar(5)
        self.entrar("agente")
        falso = SimpleUploadedFile("nota.pdf", b"<html>nao e pdf</html>", content_type="application/pdf")
        resposta = self.client.post(self.url, {"orgao": "ANTT", "numero": "X", "arquivo": falso})
        self.assertContains(resposta, "Envie um PDF, JPG ou PNG")

    def test_outra_agencia_nao_ve_a_lista(self):
        criar_agente("agente_b", criar_agencia("Agência B"))
        self.entrar("agente_b")
        self.assertEqual(self.client.get(self.url).status_code, 404)
        self.assertEqual(
            self.client.get(f"/agente/excursoes/{self.excursao.pk}/lista-oficial.csv").status_code, 404
        )


class CadastroEAprovacaoDeAgencia(CasoSire):
    def setUp(self):
        super().setUp()
        self.admin = User.objects.create_user("admin_teste", password=SENHA, is_staff=True)

    def cadastrar(self):
        return self.client.post("/agencias/cadastro/", {
            "agencia_nome": "Agência Nova Fictícia", "cnpj": CNPJ_TESTE, "cadastur": "CAD-TESTE-1",
            "telefone": "(16) 90000-0000", "first_name": "Rita", "last_name": "Fictícia",
            "email": "rita@exemplo.invalid", "username": "agente_nova",
            "password1": "Senha-ficticia-123", "password2": "Senha-ficticia-123", "aceite": "on",
        })

    def enviar_comprovante(self, tipo, validade=None):
        dados = {"acao": "comprovante", "tipo": tipo, "numero": f"{tipo}-123", "arquivo": pdf()}
        if validade:
            dados["validade"] = validade
        return self.client.post("/agente/verificacao/", dados)

    def test_agencias_existentes_continuam_aprovadas(self):
        self.assertEqual(criar_agencia().status, StatusAgencia.APROVADA)

    def test_fluxo_completo_cadastro_analise_correcao_e_aprovacao(self):
        self.assertRedirects(self.cadastrar(), "/agente/verificacao/")
        agencia = Agencia.objects.get(nome="Agência Nova Fictícia")
        self.assertEqual(agencia.status, StatusAgencia.EM_CADASTRO)
        self.assertEqual(agencia.cnpj, "11222333000181")

        # Rascunho pode; publicar não, enquanto não aprovada.
        self.client.post("/agente/excursoes/nova/", dados_excursao())
        excursao = Excursao.objects.get(agencia=agencia)
        self.client.post(f"/agente/excursoes/{excursao.pk}/embarques/novo/", {"local": "Terminal fictício", "horario": "06:00"})
        resposta = self.client.post(f"/agente/excursoes/{excursao.pk}/publicar/", follow=True)
        self.assertContains(resposta, "ainda não foi aprovada")
        excursao.refresh_from_db()
        self.assertEqual(excursao.status, StatusExcursao.RASCUNHO)

        resposta = self.client.post("/agente/verificacao/", {"acao": "enviar"}, follow=True)
        self.assertContains(resposta, "Ainda falta")
        self.assertContains(
            self.enviar_comprovante("CADASTUR", (date.today() - timedelta(days=1)).isoformat()),
            "está vencido",
        )
        for tipo in ("CADASTUR", "ARTESP", "CRLV"):
            self.enviar_comprovante(tipo)
        self.client.post("/agente/verificacao/", {"acao": "enviar"})
        agencia.refresh_from_db()
        self.assertEqual(agencia.status, StatusAgencia.EM_ANALISE)
        self.assertContains(self.client.post("/agente/verificacao/", {"acao": "enviar"}, follow=True), "em análise")

        # Administrador recusa um documento e pede correção.
        self.client.logout()
        self.client.force_login(self.admin)
        url_adm = f"/administracao/agencias/{agencia.pk}/"
        self.assertContains(self.client.get("/administracao/agencias/"), "Agência Nova Fictícia")
        crlv = agencia.comprovantes.get(tipo="CRLV")
        self.client.post(url_adm, {"acao": "recusar", "comprovante": crlv.pk, "motivo": ""})
        crlv.refresh_from_db()
        self.assertEqual(crlv.situacao, SituacaoComprovante.PENDENTE)
        self.client.post(url_adm, {"acao": "recusar", "comprovante": crlv.pk, "motivo": "Placa ilegível"})
        resposta = self.client.post(url_adm, {"acao": "decidir", "decisao": "aprovar"}, follow=True)
        self.assertContains(resposta, "aceite todos os comprovantes")
        self.client.post(url_adm, {"acao": "decidir", "decisao": "correcao", "parecer": "Reenvie o CRLV legível."})
        agencia.refresh_from_db()
        self.assertEqual(agencia.status, StatusAgencia.CORRECAO)

        # Agência vê o motivo, reenvia e volta para análise.
        self.client.force_login(User.objects.get(username="agente_nova"))
        resposta = self.client.get("/agente/verificacao/")
        self.assertContains(resposta, "Placa ilegível")
        self.assertContains(resposta, "3 de 4 prontos")  # CRLV recusado não conta
        self.assertContains(resposta, "Reenvie o CRLV legível.")
        self.enviar_comprovante("CRLV")
        self.client.post("/agente/verificacao/", {"acao": "enviar"})
        agencia.refresh_from_db()
        self.assertEqual(agencia.status, StatusAgencia.EM_ANALISE)
        self.assertFalse(agencia.comprovantes.filter(situacao=SituacaoComprovante.RECUSADO).exists())

        # Administrador aceita tudo e aprova; agora publica.
        self.client.force_login(self.admin)
        for comprovante in agencia.comprovantes.all():
            self.client.post(url_adm, {"acao": "aceitar", "comprovante": comprovante.pk})
        self.client.post(url_adm, {"acao": "decidir", "decisao": "aprovar"})
        agencia.refresh_from_db()
        self.assertEqual(agencia.status, StatusAgencia.APROVADA)
        self.client.force_login(User.objects.get(username="agente_nova"))
        self.client.post(f"/agente/excursoes/{excursao.pk}/publicar/")
        excursao.refresh_from_db()
        self.assertEqual(excursao.status, StatusExcursao.PUBLICADA)

    def test_catalogo_esconde_agencia_nao_aprovada(self):
        agencia = criar_agencia("Agência Suspensa Fictícia")
        excursao, _ = criar_excursao(agencia, "Pacote escondido")
        agencia.status = StatusAgencia.CORRECAO
        agencia.save()
        self.assertNotContains(self.client.get("/"), "Pacote escondido")
        self.assertEqual(self.client.get(f"/excursao/{excursao.pk}/").status_code, 404)

    def test_cnpj_invalido_ou_repetido(self):
        dados = {"agencia_nome": "X", "cnpj": "11.222.333/0001-82"}
        self.assertContains(self.client.post("/agencias/cadastro/", dados), "CNPJ inválido")
        self.cadastrar()
        self.client.logout()
        self.assertContains(self.cadastrar(), "Já existe uma agência com este CNPJ")

    def test_so_administrador_analisa_e_cada_agencia_baixa_os_seus(self):
        agencia = criar_agencia("Agência A")
        comprovante = ComprovanteAgencia.objects.create(
            agencia=agencia, tipo="CRLV", numero="1", arquivo=PDF,
            nome_arquivo="crlv.pdf", tipo_arquivo="application/pdf",
        )
        criar_agente("agente_b", criar_agencia("Agência B"))
        self.entrar("agente_b")
        self.assertEqual(self.client.get("/administracao/agencias/").status_code, 403)
        self.assertEqual(self.client.get(f"/comprovantes/{comprovante.pk}/").status_code, 403)
        criar_agente("agente_a", agencia)
        self.client.force_login(User.objects.get(username="agente_a"))
        self.assertEqual(self.client.get(f"/comprovantes/{comprovante.pk}/").content, PDF)
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(f"/comprovantes/{comprovante.pk}/").status_code, 200)

    def test_gerar_cpf_de_teste_tem_digitos_validos(self):
        from sire.models import cpf_valido

        self.assertTrue(all(cpf_valido(gerar_cpf(n)) for n in range(1, 50)))


class CompletarDadosDoViajante(CasoSire):
    """Reservas antigas (sem documento) são completadas pelo passageiro antes da viagem."""

    def setUp(self):
        super().setUp()
        self.agencia = criar_agencia()
        self.excursao, self.ponto = criar_excursao(self.agencia, capacidade=4)
        self.p1 = criar_passageiro("p1")
        self.antiga = Reserva.objects.create(
            passageiro=self.p1, excursao=self.excursao, ponto_embarque=self.ponto, titular=True
        )
        self.url = f"/minhas-reservas/{self.antiga.pk}/viajante/"

    def test_reserva_antiga_mostra_aviso_e_e_completada(self):
        self.entrar("p1")
        self.assertContains(self.client.get("/minhas-reservas/"), "Completar dados")
        resposta = self.client.post(self.url, {**viajante(1), "cpf": ""})
        self.assertContains(resposta, "Quem compra precisa informar o CPF")
        resposta = self.client.post(self.url, viajante(1))
        self.assertRedirects(resposta, "/minhas-reservas/")
        self.antiga.refresh_from_db()
        self.assertEqual(self.antiga.rg_orgao, "SSP/SP")
        self.assertFalse(self.antiga.dados_incompletos)
        self.assertContains(self.client.get("/minhas-reservas/"), "Corrigir dados do viajante")

    def test_nao_repete_documento_de_outra_vaga(self):
        Reserva.objects.create(
            passageiro=criar_passageiro("p2"), excursao=self.excursao, ponto_embarque=self.ponto,
            titular=True, **{k: v for k, v in viajante(2).items() if k != "ponto_embarque"},
        )
        self.entrar("p1")
        resposta = self.client.post(self.url, {**viajante(3), "cpf": viajante(2)["cpf"]})
        self.assertContains(resposta, "já tem uma vaga nesta excursão")

    def test_so_o_dono_e_so_antes_da_viagem(self):
        criar_passageiro("p3")
        self.entrar("p3")
        self.assertEqual(self.client.get(self.url).status_code, 404)
        Excursao.objects.filter(pk=self.excursao.pk).update(data_saida=date.today() - timedelta(days=1))
        self.entrar("p1")
        self.assertRedirects(self.client.get(self.url), "/minhas-reservas/")
        self.assertNotContains(self.client.get("/minhas-reservas/"), "Completar dados")

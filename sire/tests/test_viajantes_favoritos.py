"""EVO-RF-08 (dados do viajante em cada vaga) e EVO-RF-09 (favoritos). Dados fictícios."""

from datetime import date

from sire.models import Favorito, Reserva, cpf_valido, mascarar_cpf, mascarar_rg

from .base import (
    CasoSire,
    criar_agencia,
    criar_agente,
    criar_excursao,
    criar_passageiro,
    viajante,
)

CPF_TESTE = "111.444.777-35"  # número de teste com dígitos válidos, não pertence a ninguém conhecido


class DadosDoViajante(CasoSire):
    def setUp(self):
        super().setUp()
        self.agencia = criar_agencia()
        self.excursao, self.ponto = criar_excursao(self.agencia, capacidade=4)
        self.p1 = criar_passageiro("p1")
        self.url = f"/excursao/{self.excursao.pk}/reservar/"

    def reservar(self, numero=None, **dados):
        return self.client.post(
            self.url, {**viajante(numero, **dados), "ponto_embarque": self.ponto.pk}
        )

    def test_cpf_validado_e_guardado_sem_pontuacao(self):
        self.assertTrue(cpf_valido(CPF_TESTE))
        self.assertFalse(cpf_valido("111.444.777-36"))
        self.assertFalse(cpf_valido("000.000.000-00"))
        self.entrar("p1")
        resposta = self.reservar(cpf="111.444.777-36")
        self.assertContains(resposta, "CPF inválido")
        self.reservar(cpf=CPF_TESTE, rg_numero="12.345.678-x", rg_orgao=" ssp/sp ")
        reserva = Reserva.objects.get()
        self.assertEqual(reserva.cpf, "11144477735")
        self.assertEqual((reserva.rg_numero, reserva.rg_orgao), ("12345678X", "SSP/SP"))
        self.assertTrue(reserva.titular)

    def test_comprador_precisa_de_rg_com_orgao_e_cpf(self):
        self.entrar("p1")
        self.assertContains(self.reservar(cpf=""), "Quem compra precisa informar o CPF")
        self.assertContains(self.reservar(rg_numero=""), "Quem compra precisa informar o RG")
        self.assertContains(self.reservar(rg_orgao=""), "órgão emissor")
        self.assertFalse(Reserva.objects.exists())

    def test_acompanhante_pode_ter_so_rg_ou_so_cpf(self):
        self.entrar("p1")
        self.reservar(1)
        self.assertContains(self.client.get(self.url), "CPF (se tiver)")
        self.reservar(2, cpf="", telefone_viajante="")
        self.reservar(3, rg_numero="", rg_orgao="")
        resposta = self.reservar(4, rg_numero="", rg_orgao="", cpf="")
        self.assertContains(resposta, "RG (com órgão emissor) ou o CPF")
        self.assertEqual(Reserva.objects.filter(passageiro=self.p1).count(), 3)
        self.assertEqual(Reserva.objects.filter(passageiro=self.p1, titular=True).count(), 1)

    def test_campos_obrigatorios_e_data_futura(self):
        self.entrar("p1")
        resposta = self.client.post(self.url, {"ponto_embarque": self.ponto.pk})
        self.assertEqual(resposta.status_code, 200)
        resposta = self.reservar(nascimento_viajante="2999-01-01")
        self.assertContains(resposta, "não pode estar no futuro")
        resposta = self.reservar(telefone_viajante="123")
        self.assertContains(resposta, "telefone com DDD")
        self.assertFalse(Reserva.objects.exists())

    def test_primeira_vaga_sugere_dados_da_conta_e_segunda_pede_acompanhante(self):
        self.p1.first_name, self.p1.last_name = "Ana", "Fictícia"
        self.p1.save()
        self.p1.perfil.data_nascimento = date(1995, 3, 10)
        self.p1.perfil.save()
        self.entrar("p1")
        pagina = self.client.get(self.url)
        self.assertContains(pagina, 'value="Ana Fictícia"')
        self.assertContains(pagina, "Quem compra informa RG com órgão emissor e CPF")
        self.reservar(1)
        pagina = self.client.get(self.url)
        self.assertContains(pagina, "informe os dados")
        self.assertNotContains(pagina, 'value="Ana Fictícia"')

    def test_mesmo_rg_ou_mesmo_cpf_nao_ocupa_duas_vagas(self):
        self.entrar("p1")
        self.reservar(5)
        dados = viajante(5)
        resposta = self.reservar(6, rg_numero=dados["rg_numero"])
        self.assertContains(resposta, "já tem uma vaga nesta excursão")
        resposta = self.reservar(7, cpf=dados["cpf"], rg_numero="", rg_orgao="")
        self.assertContains(resposta, "já tem uma vaga nesta excursão")
        self.assertEqual(Reserva.objects.count(), 1)

    def test_minhas_reservas_mostra_documentos_mascarados(self):
        self.entrar("p1")
        self.reservar(cpf=CPF_TESTE)
        resposta = self.client.get("/minhas-reservas/")
        self.assertContains(resposta, "***.***.777-35")
        self.assertContains(resposta, "(comprador)")
        self.assertNotContains(resposta, "11144477735")
        self.assertEqual(mascarar_rg("991234567"), "*****4567")
        self.assertEqual(mascarar_cpf("11144477735"), "***.***.777-35")

    def test_agente_ve_lista_de_embarque_completa(self):
        criar_agente("agente", self.agencia)
        self.entrar("p1")
        self.reservar(7, nome_viajante="Comprador Fictício")
        self.client.logout()
        self.entrar("agente")
        resposta = self.client.get(f"/agente/excursoes/{self.excursao.pk}/passageiros/")
        self.assertContains(resposta, "Comprador Fictício")
        self.assertContains(resposta, "990000007 SSP/SP")
        self.assertContains(resposta, viajante(7)["cpf"])
        self.assertContains(resposta, "(16) 90000-0000")

    def test_mesmo_documento_em_outra_excursao_e_permitido(self):
        outra, ponto = criar_excursao(self.agencia, "Outra", capacidade=2)
        self.entrar("p1")
        self.reservar(8)
        self.client.post(
            f"/excursao/{outra.pk}/reservar/", {**viajante(8), "ponto_embarque": ponto.pk}
        )
        self.assertEqual(Reserva.objects.filter(rg_numero="990000008").count(), 2)


class Favoritos(CasoSire):
    def setUp(self):
        super().setUp()
        self.agencia = criar_agencia()
        self.excursao, _ = criar_excursao(self.agencia, "Praia fictícia")
        criar_passageiro("p1")
        self.url = f"/excursao/{self.excursao.pk}/favorito/"

    def test_coracao_salva_e_remove(self):
        self.entrar("p1")
        resposta = self.client.post(self.url, {"next": "/"})
        self.assertRedirects(resposta, "/", fetch_redirect_response=False)
        self.assertEqual(Favorito.objects.count(), 1)
        catalogo = self.client.get("/")
        self.assertContains(catalogo, 'aria-pressed="true"')
        lista = self.client.get("/minha-conta/favoritos/")
        self.assertContains(lista, "Praia fictícia")
        self.client.post(self.url)
        self.assertFalse(Favorito.objects.exists())
        self.assertContains(self.client.get("/minha-conta/favoritos/"), "ainda não tem favoritos")

    def test_next_externo_e_ignorado(self):
        self.entrar("p1")
        resposta = self.client.post(self.url, {"next": "https://exemplo.invalid/"})
        self.assertRedirects(
            resposta, f"/excursao/{self.excursao.pk}/", fetch_redirect_response=False
        )

    def test_so_aceita_post_e_passageiro(self):
        self.entrar("p1")
        self.assertEqual(self.client.get(self.url).status_code, 405)
        self.client.logout()
        criar_agente("agente", self.agencia)
        self.entrar("agente")
        self.assertEqual(self.client.post(self.url).status_code, 403)
        self.assertNotContains(self.client.get("/"), "form-coracao")
        self.assertFalse(Favorito.objects.exists())

    def test_visitante_ve_coracao_que_leva_ao_login(self):
        resposta = self.client.get("/")
        self.assertContains(resposta, "Entre para salvar")
        self.assertEqual(self.client.post(self.url).status_code, 302)
        self.assertFalse(Favorito.objects.exists())

    def test_rascunho_nao_pode_ser_favoritado(self):
        rascunho, _ = criar_excursao(self.agencia, "Rascunho", publicada=False)
        self.entrar("p1")
        self.assertEqual(self.client.post(f"/excursao/{rascunho.pk}/favorito/").status_code, 404)

    def test_cada_um_ve_so_os_seus(self):
        Favorito.objects.create(usuario=criar_passageiro("p2"), excursao=self.excursao)
        self.entrar("p1")
        self.assertNotContains(self.client.get("/minha-conta/favoritos/"), "Praia fictícia")


class AbasDaConta(CasoSire):
    def test_reservas_e_favoritos_ficam_dentro_de_minha_conta(self):
        criar_passageiro("p1")
        self.entrar("p1")
        conta = self.client.get("/minha-conta/")
        self.assertContains(conta, 'href="/minhas-reservas/"')
        self.assertContains(conta, 'href="/minha-conta/favoritos/"')
        reservas = self.client.get("/minhas-reservas/")
        self.assertContains(reservas, "Minha conta")
        self.assertContains(reservas, 'aria-current="page">Minhas reservas')

    def test_agente_nao_tem_abas_de_passageiro(self):
        criar_agente("agente", criar_agencia())
        self.entrar("agente")
        conta = self.client.get("/minha-conta/")
        self.assertNotContains(conta, 'href="/minha-conta/favoritos/"')

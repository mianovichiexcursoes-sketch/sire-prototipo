"""EVO-RF-08 (dados do viajante em cada vaga) e EVO-RF-09 (favoritos). Dados fictícios."""

from datetime import date

from sire.models import Favorito, Reserva, cpf_valido, mascarar_documento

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

    def reservar(self, **dados):
        return self.client.post(self.url, {**viajante(**dados), "ponto_embarque": self.ponto.pk})

    def test_cpf_validado_e_guardado_sem_pontuacao(self):
        self.assertTrue(cpf_valido(CPF_TESTE))
        self.assertFalse(cpf_valido("111.444.777-36"))
        self.assertFalse(cpf_valido("000.000.000-00"))
        self.entrar("p1")
        resposta = self.reservar(documento_tipo="CPF", documento_numero="111.444.777-36")
        self.assertContains(resposta, "CPF inválido")
        self.reservar(documento_tipo="CPF", documento_numero=CPF_TESTE)
        self.assertEqual(Reserva.objects.get().documento_numero, "11144477735")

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
        self.assertContains(pagina, "Preenchemos com os dados da sua conta")
        self.reservar(numero=1)
        pagina = self.client.get(self.url)
        self.assertContains(pagina, "informe os dados")
        self.assertNotContains(pagina, 'value="Ana Fictícia"')

    def test_minhas_reservas_mostra_documento_mascarado(self):
        self.entrar("p1")
        self.reservar(documento_tipo="CPF", documento_numero=CPF_TESTE)
        resposta = self.client.get("/minhas-reservas/")
        self.assertContains(resposta, "***.***.777-35")
        self.assertNotContains(resposta, "11144477735")
        self.assertEqual(mascarar_documento("RG", "991234567"), "*****4567")

    def test_agente_ve_lista_de_embarque_completa(self):
        criar_agente("agente", self.agencia)
        self.entrar("p1")
        self.reservar(numero=7, nome_viajante="Acompanhante Fictício")
        self.client.logout()
        self.entrar("agente")
        resposta = self.client.get(f"/agente/excursoes/{self.excursao.pk}/passageiros/")
        self.assertContains(resposta, "Acompanhante Fictício")
        self.assertContains(resposta, "RG 990000007")
        self.assertContains(resposta, "(16) 90000-0000")

    def test_mesmo_documento_em_outra_excursao_e_permitido(self):
        outra, ponto = criar_excursao(self.agencia, "Outra", capacidade=2)
        self.entrar("p1")
        self.reservar(numero=5)
        self.client.post(
            f"/excursao/{outra.pk}/reservar/", {**viajante(numero=5), "ponto_embarque": ponto.pk}
        )
        self.assertEqual(Reserva.objects.filter(documento_numero="990000005").count(), 2)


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

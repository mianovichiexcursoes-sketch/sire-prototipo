"""Protocolo complementar: dados sintéticos, banco descartável, sem acesso ao Render.

Executar da raiz: PYTHONPATH=documentacao/verificacao-2026-12-07:$PYTHONPATH
python manage.py test test_seguranca_revisao --verbosity 2
Uma falha neste arquivo é um achado a analisar, não uma aprovação.
"""
import csv
import io
from django.test import TestCase, Client, override_settings
from sire.tests.base import criar_agencia, criar_agente, criar_passageiro, criar_excursao
from sire.models import Reserva, Agencia, PerfilUsuario
from sire import lista_oficial


@override_settings(ALLOWED_HOSTS=['testserver'], DEBUG=False)
class SegurancaComplementar(TestCase):
    def setUp(self):
        self.a = criar_agencia('Agência sintética A')
        self.b = criar_agencia('Agência sintética B')
        self.agente = criar_agente('agente_seg_a', self.a)
        self.outro = criar_agente('agente_seg_b', self.b)
        self.passageiro = criar_passageiro('passageiro_seg')
        self.excursao, self.ponto = criar_excursao(self.a)
        self.lista = f'/agente/excursoes/{self.excursao.pk}/lista-oficial.csv'

    def test_SEC01_troca_id_nao_revela_lista_de_outra_agencia(self):
        self.client.force_login(self.outro)
        self.assertEqual(self.client.get(self.lista).status_code, 404)
        self.client.force_login(self.agente)
        self.assertEqual(self.client.get(self.lista).status_code, 200)

    def test_SEC02_passageiro_nao_eleva_privilegio_por_url(self):
        self.client.force_login(self.passageiro)
        self.assertEqual(self.client.get(self.lista).status_code, 403)
        self.assertEqual(self.client.get('/administracao/agencias/').status_code, 403)
        self.assertFalse(self.passageiro.is_staff)

    def test_SEC03_post_sem_csrf_nao_cria_agencia(self):
        client = Client(enforce_csrf_checks=True)
        antes = Agencia.objects.count()
        resposta = client.post('/agencias/cadastro/', {'nome': 'Não gravar'})
        self.assertEqual(resposta.status_code, 403)
        self.assertEqual(Agencia.objects.count(), antes)

    def test_SEC04_retorno_login_nao_redireciona_para_dominio_externo(self):
        resposta = self.client.post('/login/?next=https://externo.invalid/', {
            'username': self.passageiro.username, 'password': 'Senha-de-teste-123'})
        self.assertEqual(resposta.status_code, 302)
        self.assertNotIn('externo.invalid', resposta['Location'])
        self.assertIn('_auth_user_id', self.client.session)

    def test_SEC05_busca_sql_nao_altera_nem_expoe_registros(self):
        antes = (Agencia.objects.count(), Reserva.objects.count(), PerfilUsuario.objects.count())
        resposta = self.client.get('/buscar/', {'destino': "' OR 1=1 --"})
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(antes, (Agencia.objects.count(), Reserva.objects.count(), PerfilUsuario.objects.count()))
        self.assertNotContains(resposta, self.excursao.titulo)

    def test_SEC06_titulo_persistido_e_escapado_no_html(self):
        # Confere a resposta HTML; não equivale a execução em navegador.
        marcador = '<script>window.__sire_teste=1</script>'
        self.excursao.titulo = marcador
        self.excursao.save(update_fields=['titulo'])
        resposta = self.client.get(f'/excursao/{self.excursao.pk}/')
        self.assertContains(resposta, '&lt;script&gt;window.__sire_teste=1&lt;/script&gt;')
        self.assertNotContains(resposta, marcador)

    def test_SEC07_csv_neutraliza_formula_no_nome_do_viajante(self):
        # Fórmula aritmética inofensiva; nenhum aplicativo externo é aberto.
        Reserva.objects.create(excursao=self.excursao, ponto_embarque=self.ponto,
            passageiro=self.passageiro, nome_viajante='=1+1')
        texto = lista_oficial.csv_da_lista(self.excursao, lista_oficial.linhas(self.excursao))
        linhas = list(csv.reader(io.StringIO(texto), delimiter=';'))
        celula = linhas[3][1]
        self.assertFalse(celula.startswith(('=', '+', '-', '@')), repr(celula))

    def test_SEC07b_variantes_e_delimitadores_preservam_celula_textual(self):
        reserva = Reserva.objects.create(excursao=self.excursao, ponto_embarque=self.ponto,
            passageiro=self.passageiro)
        self.client.force_login(self.agente)
        exemplos = ['=1+1', '+1+1', '-1+1', '@SUM(1)', '\t=1+1', '\r=1+1',
            '\n=1+1', '  =1+1', '＝1+1', '=1+1";=2+2']
        self.assertEqual(lista_oficial._celula_textual_segura('\x00=1+1'), "'\x00=1+1")
        for nome in exemplos:
            with self.subTest(nome=repr(nome)):
                reserva.nome_viajante = nome
                reserva.save(update_fields=['nome_viajante'])
                resposta = self.client.get(self.lista)
                linhas = list(csv.reader(io.StringIO(resposta.content.decode()), delimiter=';'))
                self.assertEqual(len(linhas[3]), 10)
                self.assertEqual(linhas[3][1], "'" + nome)
                reserva.refresh_from_db()
                self.assertEqual(reserva.nome_viajante, nome)
        reserva.nome_viajante = 'Pessoa Fictícia; Sobrenome'
        reserva.save(update_fields=['nome_viajante'])
        linhas = list(csv.reader(io.StringIO(self.client.get(self.lista).content.decode()), delimiter=';'))
        self.assertEqual(linhas[3][1], reserva.nome_viajante)

    def test_SEC08_erro_404_nao_exibe_traceback(self):
        resposta = self.client.get('/pagina-inexistente-teste-sire/')
        self.assertEqual(resposta.status_code, 404)
        self.assertNotContains(resposta, 'Traceback', status_code=404)
        self.assertNotContains(resposta, 'SECRET_KEY', status_code=404)

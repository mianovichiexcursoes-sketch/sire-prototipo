"""Reprodução local por HTTP real. Não acessa nem modifica o Render.

Uso: python reproduzir_http.py CAMINHO_DO_CHECKOUT PASTA_DE_EVIDENCIAS
Executar com as dependências do requirements.txt do checkout já instaladas.
Cria banco SQLite e credenciais descartáveis; não registra senhas ou cookies.
"""
import csv
import datetime as dt
import hashlib
import http.cookiejar
import io
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request


class SemRedirecionamento(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def main():
    repo, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    sha = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=repo, text=True).strip()
    if sha != '5f2a5292a9c870bcca651f6d17924d961832ab12':
        raise SystemExit('O checkout deve estar no commit de revisão indicado no protocolo.')
    if subprocess.check_output(['git', 'status', '--porcelain'], cwd=repo, text=True).strip():
        raise SystemExit('O checkout deve estar limpo antes da reprodução.')
    report = {'codigo': sha, 'inicio_utc': dt.datetime.now(dt.timezone.utc).isoformat(),
              'execucao': 'HTTP real local, sem navegador gráfico', 'passos': [],
              'limites': ['SQLite; não revalida bloqueios do PostgreSQL',
                         'Não mede usabilidade, carga ou segurança abrangente',
                         'Não configura armazenamento externo nem e-mail real']}
    senha = secrets.token_urlsafe(30)
    with tempfile.TemporaryDirectory(prefix='sire-repro-http-') as temp:
        os.environ.update(DJANGO_SETTINGS_MODULE='sire_project.settings',
            DJANGO_SECRET_KEY=secrets.token_urlsafe(48), SIRE_DEMO_SENHA=senha,
            SIRE_DB_ENGINE='sqlite', SIRE_SQLITE_PATH=str(Path(temp)/'repro.sqlite3'),
            SIRE_DEBUG='1', SIRE_ALLOWED_HOSTS='127.0.0.1,localhost', DATABASE_URL='',
            SIRE_DRIVE_CLIENT_ID='', SIRE_DRIVE_CLIENT_SECRET='', SIRE_DRIVE_REFRESH_TOKEN='')
        env = os.environ.copy()
        for command in [['check'], ['migrate', '--noinput'], ['criar_demo']]:
            name = command[0]
            with (out/(name+'.log')).open('w') as log:
                done = subprocess.run([sys.executable, 'manage.py', *command], cwd=repo,
                                      env=env, stdout=log, stderr=subprocess.STDOUT)
            report['passos'].append({'etapa': name, 'codigo_retorno': done.returncode})
            if done.returncode:
                raise RuntimeError('Falha no comando '+name)
        sys.path.insert(0, str(repo))
        import django
        django.setup()
        from django.db import connection
        from sire.models import Excursao, Reserva, StatusExcursao
        from sire.tests.base import gerar_cpf
        report['ambiente'] = {'python': sys.version.split()[0], 'django': django.get_version(),
                              'banco': connection.vendor,
                              'sqlite': __import__('sqlite3').sqlite_version}
        with socket.socket() as s:
            s.bind(('127.0.0.1', 0))
            port = s.getsockname()[1]
        base = f'http://127.0.0.1:{port}'
        logpath = out/'servidor-local.log'
        with logpath.open('w') as log:
            server = subprocess.Popen([sys.executable, 'manage.py', 'runserver',
                f'127.0.0.1:{port}', '--noreload', '--nothreading'], cwd=repo, env=env,
                stdout=log, stderr=subprocess.STDOUT)
            def session():
                jar = http.cookiejar.CookieJar()
                return jar, urllib.request.build_opener(
                    urllib.request.HTTPCookieProcessor(jar), SemRedirecionamento())
            def request(browser, path, data=None, expected=200):
                jar, opener = browser
                headers = {}
                if data is not None:
                    token = next(c.value for c in jar if c.name == 'csrftoken')
                    data = {**data, 'csrfmiddlewaretoken': token}
                    headers['Referer'] = base+path
                req = urllib.request.Request(base+path,
                    data=None if data is None else urllib.parse.urlencode(data).encode(), headers=headers)
                try:
                    response = opener.open(req, timeout=15)
                except urllib.error.HTTPError as error:
                    response = error
                body = response.read().decode('utf-8')
                report['passos'].append({'metodo': req.get_method(), 'rota': path,
                    'esperado': expected, 'observado': response.code})
                if response.code != expected:
                    raise AssertionError(f'{req.get_method()} {path}: {response.code}, esperado {expected}')
                return body
            try:
                for _ in range(100):
                    try:
                        with urllib.request.urlopen(base+'/', timeout=1) as ready:
                            if ready.status == 200:
                                break
                    except (urllib.error.URLError, OSError):
                        if server.poll() is not None:
                            raise RuntimeError('Servidor encerrou antes de ficar disponível.')
                        time.sleep(.1)
                else:
                    raise RuntimeError('Servidor local indisponível.')
                agent, passenger = session(), session()
                request(agent, '/login/')
                request(agent, '/login/', {'username': 'demo_agente', 'password': senha}, 302)
                request(agent, '/agente/excursoes/nova/')
                title = 'Reprodução acadêmica — dados fictícios'
                request(agent, '/agente/excursoes/nova/', {'titulo': title,
                    'destino': 'Destino sintético', 'data_saida': (dt.date.today()+dt.timedelta(days=60)).isoformat(),
                    'valor': '100.00', 'capacidade': '3'}, 302)
                trip = Excursao.objects.get(titulo=title)
                path = f'/agente/excursoes/{trip.pk}/embarques/novo/'
                request(agent, path)
                request(agent, path, {'local': 'Terminal fictício da reprodução', 'horario': '07:00'}, 302)
                point = trip.pontos_embarque.get()
                request(agent, f'/agente/excursoes/{trip.pk}/publicar/', {}, 302)
                trip.refresh_from_db()
                assert trip.status == StatusExcursao.PUBLICADA
                request(passenger, '/login/')
                request(passenger, '/login/', {'username': 'DEMO_PASSAGEIRO', 'password': senha}, 302)
                path = f'/excursao/{trip.pk}/reservar/'
                request(passenger, path)
                name = '=1+1 Pessoa Fictícia'
                request(passenger, path, {'ponto_embarque': point.pk, 'nome_viajante': name,
                    'nascimento_viajante': '1990-05-20', 'rg_numero': '990042424',
                    'rg_orgao': 'SSP/SP', 'cpf': gerar_cpf(4242),
                    'telefone_viajante': '(16) 90000-0000'}, 302)
                assert title in request(passenger, '/minhas-reservas/')
                request(agent, f'/agente/excursoes/{trip.pk}/reservas/')
                raw = request(agent, f'/agente/excursoes/{trip.pk}/lista-oficial.csv')
                rows = list(csv.reader(io.StringIO(raw), delimiter=';'))
                assert rows[3][1] == "'"+name
                booking = Reserva.objects.get(excursao=trip)
                assert booking.nome_viajante == name
                report['conferencias'] = {'excursao_publicada': True, 'reservas_gravadas': 1,
                    'capacidade': trip.capacidade, 'vagas_disponiveis': trip.calcular_disponibilidade(),
                    'login_maiusculo': True, 'csv_neutralizado': True,
                    'nome_original_preservado_no_banco': True}
                report['resultado'] = 'conforme'
            except Exception as error:
                report['resultado'] = 'falha'
                report['erro'] = type(error).__name__+': '+str(error)
                raise
            finally:
                server.terminate()
                server.wait(timeout=10)
                report['fim_utc'] = dt.datetime.now(dt.timezone.utc).isoformat()
                (out/'resultado-http.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
                manifest = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                            for p in out.glob('*') if p.is_file() and p.name!='sha256.json'}
                (out/'sha256.json').write_text(json.dumps(manifest, indent=2)+'\n')
        print(json.dumps(report['conferencias'], ensure_ascii=False))


if __name__ == '__main__':
    main()

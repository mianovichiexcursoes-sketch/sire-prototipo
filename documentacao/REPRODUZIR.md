# Roteiro de execução local — versão documental de 07/12/2026

A execução complementar examinou o código `720dc3e31bbf0db343ed66758dce565bcb1656d8` e verificou a correção em `5f2a5292a9c870bcca651f6d17924d961832ab12`. A suíte e os testes complementares foram executados em ambiente isolado Linux com Python 3.14.10, Django 6.1.2, SQLite e PostgreSQL 18.6. Na avaliação posterior, um checkout novo e uma venv nova foram usados para instalar as dependências e executar o fluxo por HTTP real com SQLite. As [evidências da reprodução](avaliacao-etapa4/AVALIACAO_E_CONTINUIDADE.md) distinguem esse ensaio automatizado de navegação em navegador gráfico e de reprodução por outro leitor.

## Preparação

Use Git e Python compatível com o projeto (a CI especifica Python 3.14), em uma pasta nova. Não reutilize o banco ou as credenciais do site público.

```bash
git clone https://github.com/mianovichiexcursoes-sketch/sire-prototipo.git sire-reproducao
cd sire-reproducao
git checkout 5f2a5292a9c870bcca651f6d17924d961832ab12
python -m venv .venv
```

No Windows, se necessário use `py` para criar a venv; os comandos seguintes usam o executável dela.

### Linux/macOS

```bash
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python manage.py check
.venv/bin/python manage.py migrate
.venv/bin/python manage.py runserver 127.0.0.1:8000
```

### Windows PowerShell

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

Abra `http://127.0.0.1:8000/`. Sem configuração adicional, o projeto usa SQLite. Inicialmente não há obrigação de aparecerem excursões: é preciso preparar os dados fictícios.

## Dados fictícios e perfis

Na pasta nova, defina localmente `SIRE_DEMO_SENHA` com uma senha exclusiva do ensaio e execute `manage.py criar_demo` pelo Python da venv. O comando prepara agência, agente, passageiro e excursões fictícias. Não use nem publique a senha da demo online. Consulte o código do comando para as contas geradas. Se precisar do Admin, use `manage.py createsuperuser` e responda no terminal local.

A configuração do Drive para fotos é opcional e depende de autorização própria. Sem armazenamento configurado, não declare o upload ou sua persistência verificados.

## Verificações

Execute `manage.py test` pelo Python da venv. Para confrontar os fluxos com a documentação, siga os procedimentos de VF01–VF16 no registro funcional e os critérios das extensões na especificação correspondente. Registre comando, versão, ambiente, resultado e evidência; não copie uma aprovação de rodada anterior como resultado novo.

Para concorrência, configure **PostgreSQL local de teste** conforme `.env.example` e o registro PostgreSQL. Os testes específicos de bloqueio por linha não são comprovados pelo SQLite. As migrations criam o esquema; não transferem automaticamente dados do SQLite. Nunca aplique o roteiro ao banco da demonstração pública.

## Limites

Este pacote não instala serviços externos automaticamente, não fornece credenciais e não certifica segurança, escalabilidade ou ABNT. Os ensaios complementares de segurança têm protocolo, falhas iniciais e repetição em `verificacao-2026-12-07`; não constituem auditoria abrangente. A reconstrução exata de respostas de IA não é garantida; os registros permitem examinar as alterações e executar as verificações disponíveis.

## Protocolo complementar de segurança

Na raiz do código da revisão, configure o caminho de módulos para incluir `documentacao/verificacao-2026-12-07`.

Linux/macOS:

```bash
PYTHONPATH=documentacao/verificacao-2026-12-07 .venv/bin/python manage.py test test_seguranca_revisao --verbosity 2
```

Windows PowerShell:

```powershell
$env:PYTHONPATH = "documentacao/verificacao-2026-12-07"
.\.venv\Scripts\python.exe manage.py test test_seguranca_revisao --verbosity 2
```

Depois de configurar as variáveis do PostgreSQL de teste, repita a suíte e esse comando. As variáveis de senha são preenchidas localmente, sem registrar seus valores nas evidências. O relatório explica as limitações de CSRF, simulação do Drive e inspeção de HTML.

## Reprodução HTTP automatizada da avaliação

Baixe [reproduzir_http.py](avaliacao-etapa4/reproduzir_http.py) desta mesma publicação documental e salve-o na pasta imediatamente acima do checkout do código. Esse arquivo foi acrescentado após o commit de implementação; por isso, ele não aparece dentro do checkout fixado em 5f2a529. Mantenha o checkout limpo e grave as evidências fora dele.

Após instalar as dependências, execute da raiz do checkout. Linux/macOS:

```bash
.venv/bin/python ../reproduzir_http.py . ../evidencias-http
```

Windows PowerShell:

```powershell
.\.venv\Scripts\python.exe ..\reproduzir_http.py . ..\evidencias-http
```

O roteiro confere o commit e a ausência de modificações locais, cria um SQLite temporário, gera credenciais descartáveis e sobe um servidor restrito ao próprio computador. Executa 14 requisições de aplicação com sessões e CSRF: agente cria e publica excursão e embarque; passageiro entra com usuário em maiúsculas e reserva; os dois consultam o resultado; o CSV é conferido. O esperado é uma reserva, capacidade três, duas vagas disponíveis e texto de fórmula neutralizado somente na exportação. Não use dados nem senhas reais.

Os comandos e resultados ficam na pasta de evidências indicada. A execução preliminar desta avaliação e o erro de coleta estão preservados separadamente; o roteiro atual corrige esse instrumento. Esse ensaio não comprova concorrência PostgreSQL, armazenamento externo, SMTP, usabilidade ou implantação no Render.

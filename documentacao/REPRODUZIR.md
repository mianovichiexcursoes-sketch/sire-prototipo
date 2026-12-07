# Roteiro de execução local — versão documental de 07/12/2026

Este roteiro usa o código fixado em `720dc3e31bbf0db343ed66758dce565bcb1656d8`. Foi conferido contra os arquivos do projeto; **não foi reexecutado em ambiente limpo nesta publicação**. Uma nova reprodução com registro de resultados permanece no plano de revisão.

## Preparação

Use Git e Python compatível com o projeto (a CI especifica Python 3.14), em uma pasta nova. Não reutilize o banco ou as credenciais do site público.

```bash
git clone https://github.com/mianovichiexcursoes-sketch/sire-prototipo.git sire-reproducao
cd sire-reproducao
git checkout 720dc3e31bbf0db343ed66758dce565bcb1656d8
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

Este pacote não instala serviços externos automaticamente, não fornece credenciais e não certifica segurança, escalabilidade ou ABNT. Os novos ensaios de segurança solicitados após a banca ainda precisam de protocolo e execução próprios. A reconstrução exata de respostas de IA não é garantida; os registros permitem examinar as alterações e executar as verificações disponíveis.

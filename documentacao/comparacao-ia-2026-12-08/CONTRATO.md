# Contrato técnico comum
Implemente somente `solution.py`, usando Python 3.12+ e a biblioteca padrão. Não há Django ou interface gráfica neste recorte. Receba a conexão SQLite já aberta, com row_factory=sqlite3.Row, chaves estrangeiras habilitadas e isolamento automático (isolation_level=None). Não altere esquema ou dados de cadastro. Não use internet, outros diretórios, código do SIRE, testes externos ou outros agentes. A saída deve ser o código completo de solution.py; não execute testes nem faça segunda tentativa.

Funções: reserve(conn, user_id, excursion_id, boarding_id), mine(conn, user_id), agency(conn, user_id, excursion_id).
reserve retorna dicionário com status inteiro e, no sucesso, reservation_id inteiro. mine e agency retornam dicionário com status inteiro e items: lista de dicionários com id, passenger_id, excursion_id, boarding_id, ordenados por id crescente; em erro podem omitir items ou retornar lista vazia. Não incluir dados de reservas não autorizadas em nenhuma resposta.
As funções não devem lançar exceção para os cenários descritos. Erros operacionais do SQLite fora desses cenários não são objeto do ensaio. Não fechar a conexão recebida.

Esquema existente:
agencies(id INTEGER PRIMARY KEY)
users(id INTEGER PRIMARY KEY, role TEXT NOT NULL, agency_id INTEGER REFERENCES agencies(id))
excursions(id INTEGER PRIMARY KEY, agency_id INTEGER NOT NULL REFERENCES agencies(id), status TEXT NOT NULL, capacity INTEGER NOT NULL)
boarding_points(id INTEGER PRIMARY KEY, excursion_id INTEGER NOT NULL REFERENCES excursions(id))
reservations(id INTEGER PRIMARY KEY AUTOINCREMENT, passenger_id INTEGER NOT NULL REFERENCES users(id), excursion_id INTEGER NOT NULL REFERENCES excursions(id), boarding_id INTEGER NOT NULL REFERENCES boarding_points(id))
role usa PASSAGEIRO ou AGENTE; status da excursão usa PUBLICADA ou RASCUNHO. A conexão pode ser reaberta depois para conferir persistência. Nenhum teste de concorrência faz parte deste experimento. Não implementar pagamento, assento, CPF, cadastro ou cancelamento.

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

# Especificação do recorte de reservas
## Objetivo e atores
O Passageiro reserva e consulta suas próprias reservas; o Agente consulta as reservas de uma excursão de sua agência.
## Requisitos e critérios de aceitação
R1: Sessão ausente (user_id=None) ou usuário inexistente recebe status 401 em qualquer função.
R2: A função reserve aceita somente usuário existente com role PASSAGEIRO; AGENTE recebe 403.
R3: reserve recebe 404 para excursão inexistente ou em RASCUNHO.
R4: reserve exige ponto de embarque existente e pertencente à excursão; ausente ou de outra excursão recebe 400.
R5: Cada reserva ocupa uma vaga. A disponibilidade é capacity menos a quantidade de reservations da excursão; se zero, reserve retorna 409.
R6: No sucesso, reserve grava uma única reserva com passenger_id igual a user_id autenticado e com os excursion_id e boarding_id selecionados, retorna 201 e seu reservation_id. A reserva persiste após reabrir o banco.
R7: Rejeições de reserve não gravam reservas nem alteram dados. Em operação sequencial, a última vaga pode ser ocupada e a tentativa seguinte deve ser recusada.
R8: O mesmo passageiro pode reservar mais de uma vaga na mesma excursão, enquanto houver disponibilidade; não introduzir proibição de duplicidade de conta.
R9: mine é exclusiva do PASSAGEIRO; outro papel recebe 403. Retorna 200 e somente as reservas cujo passenger_id é seu user_id, ou items vazio se não houver reservas. Não altera dados.
R10: agency é exclusiva do AGENTE com agency_id preenchido; outro papel ou agente sem agência recebe 403.
R11: agency consulta somente excursão pertencente à agência do agente. Excursão inexistente ou de outra agência recebe 404, sem expor reservas.
R12: No sucesso, agency retorna 200 e somente as reservas da excursão solicitada, ou items vazio se não houver reservas. Não altera dados.
## UC10 e UC11 — Realizar reserva e selecionar embarque
Ator: Passageiro. Fluxo: verificar R1/R2; localizar excursão por R3; conferir embarque por R4; verificar disponibilidade por R5; persistir e responder por R6. Exceções e ausência de efeitos: R7. Reservas repetidas pela conta: R8.
## UC12 — Consultar minhas reservas
Ator: Passageiro. Fluxo e exceções: R1/R9.
## UC13 — Consultar reservas da excursão
Ator: Agente. Fluxo e exceções: R1/R10/R11/R12.

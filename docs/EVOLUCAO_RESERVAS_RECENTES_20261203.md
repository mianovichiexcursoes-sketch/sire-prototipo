# EVO-RES-01 — Consulta de reservas recentes por agência

Data da solicitação: 03/12/2026 (Brasília). Extensão posterior à entrega da monografia.
Não altera a baseline ER-SIRE 2.1, os 14 UC originais, a monografia ou os slides.

## Requisito complementar
EVO-RES-RF-01: o agente autenticado e vinculado a uma agência pode consultar as reservas de suas excursões em ordem decrescente de data e identificador, com filtro opcional por viagem e paginação de 20 registros.
A interface é acessível pela navegação, Minha conta e Excursões da agência.
Campos: número, data/hora da reserva, passageiro, excursão/data de saída, embarque e assento quando houver.
Não há venda financeira, pagamento, saldo, comissão ou alteração de reserva. A fonte é Reserva, sem nova tabela ou migration.

## Rastreabilidade
Extensão da consulta UC13, sem renumerar os UC históricos. Reutiliza autorização de agente, vínculo de agência e a entidade Reserva. A consulta individual UC13 continua disponível.
View: reservas_recentes_agencia; rota: agente/reservas/; template: reservas_recentes_agencia.html.
O filtro ModelChoiceField contém somente excursões da própria agência. A consulta de Reserva é sempre restringida no servidor pelo vínculo da agência, antes do filtro.

## Critérios de aceitação
- Visitante redirecionado ao login; Passageiro recebe HTTP 403.
- Agente vê apenas reservas de sua agência, ordenadas por registro mais recente.
- Filtro por viagem restringe as reservas; identificador inválido ou alheio não retorna registros.
- Navegação, paginação com filtro e estado vazio.
- Testes automatizados em sire/tests/test_reservas_recentes.py.
Resultados de execução: consultar os checks do commit/PR; não se afirma verificação em produção até confirmação.

## Demonstração
Entrar como agente, abrir Minha conta > Últimas reservas da agência; filtrar uma viagem que tenha reserva fictícia; limpar filtro; abrir a consulta individual pelo título. Se vazio, criar uma reserva com uma conta de passageiro de demonstração, sem usar dados reais.
Na defesa, identificar como extensão posterior à entrega da monografia. Não representar reservas como pagamentos.

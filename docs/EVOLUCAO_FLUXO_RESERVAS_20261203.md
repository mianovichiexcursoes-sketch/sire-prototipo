# Extensão pós-entrega — fluxo de reserva e autoatendimento (03/12/2026)

Proposta implementada em branch isolada. A baseline ER-SIRE 2.1, monografia aceita e apresentação permanecem como registro histórico.

- Pedido de reserva individual: viagem e dados da conta; embarque e assento; revisão e envio. O fluxo visual é em três etapas com degradação para formulário único sem JavaScript. O servidor revalida os dados na gravação.
- Reservas históricas recebem CONFIRMADA pela migration 0010. Novos pedidos PENDENTE ocupam a vaga e poltrona; aprovação mantém a ocupação, recusa ou retirada libera ambas. Sem expiração automática: agente deve acompanhar pendências.
- Minha área: próximas viagens, histórico, detalhe, retirada de pedido pendente, pedido de cancelamento ou troca de ponto de embarque dentro da mesma excursão, retirada do pedido de alteração/cancelamento, histórico da resposta.
- Agente: analisa pedidos apenas da própria agência; confirma ou recusa reserva; aceita ou recusa solicitações. Operações POST com CSRF e bloqueio da excursão antes da reserva, preservando serialização do fluxo. Lista de embarque somente confirmadas.
- Não há pagamento, multa, reembolso, troca de viagem/data, tarifas por categoria, acompanhantes, notificações externas, aprovação global de conta ou equivalência completa com Airbnb/SAGTur. Cancelamento é uma demonstração de solicitação administrativa, não substitui direitos legais do consumidor.
- Campos Reserva.status, motivo_decisao, assento_liberado; nova entidade SolicitacaoReserva; migration 0010; uma solicitação pendente por reserva. 
- Testes novos em sire/tests/test_fluxo_reserva.py; adaptação do ensaio de navegador ao fluxo de três etapas. Resultados somente após CI.

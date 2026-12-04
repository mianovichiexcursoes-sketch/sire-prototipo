# Estudo — vendas manuais e bloqueio de vagas externas (03/12/2026)

Pedido da autora: estudar como tratar passageiros vendidos fora da plataforma
(balcão, WhatsApp, parceiros) para que a mesma vaga não seja vendida duas
vezes, usando como referência a ideia de sistemas de gestão de excursões e de
plataformas de hospedagem. Este estudo descreve o padrão geral; não afirma como
um produto específico funciona internamente.

## 1. O problema

Uma agência pequena vende pelo SIRE e também fora dele. Se a venda externa não
for registrada, a capacidade mostrada no catálogo fica maior que a real e o
mesmo lugar no ônibus pode ser vendido duas vezes (overbooking).

## 2. Padrões observados no mercado (descrição genérica)

| Padrão | Ideia | Prós | Contras |
| --- | --- | --- | --- |
| Bloqueio manual de disponibilidade (comum em calendários de hospedagem) | O anfitrião marca datas como indisponíveis quando aluga por fora | Simples; não exige dados do cliente | Não guarda quem ocupou; difícil conferir depois |
| Venda manual no sistema de gestão (comum em softwares de agência) | O agente lança a venda no mesmo sistema, como se fosse uma reserva | Lista de passageiros única; relatórios corretos | Exige mais campos e, em geral, controle financeiro |
| Sincronização de calendário (iCal ou API entre canais) | Os canais trocam a ocupação automaticamente | Sem trabalho manual | Exige integração com cada canal; atraso de sincronização |

## 3. Decisão para o SIRE

Foi adotado um meio-termo entre os dois primeiros padrões, coerente com o
escopo do protótipo (sem pagamento, sem CPF):

- **Venda externa (UC19 / EVO-RF-07)**: o agente registra o nome do passageiro,
  o canal (observação livre), o embarque opcional e, se o pacote tiver ônibus,
  a poltrona.
- A venda externa **conta como vaga ocupada** (disponibilidade = capacidade −
  reservas − vendas externas) e **trava a poltrona** do mesmo jeito que uma
  reserva online.
- Reserva online e venda externa usam a **mesma trava** de concorrência
  (bloqueio da linha da excursão) e a mesma restrição de poltrona única no
  banco: as duas não ficam com o mesmo lugar.
- O agente pode **liberar** a vaga (excluir a venda externa) se a venda for
  desfeita.
- A venda externa aparece nas listas de reservas e de passageiros marcada como
  "Venda externa", para o agente ter uma lista única de embarque.
- O passageiro do catálogo vê só a poltrona ocupada, nunca o nome de quem
  comprou por fora.

## 4. Regra do agente

O agente **só visualiza** os pacotes no catálogo; quem reserva pela plataforma
é o passageiro. Quando o agente vende para alguém, ele usa a venda externa.
Isso evita que a conta do agente apareça como passageira e mantém o UC10
exclusivo do perfil Passageiro.

## 5. Fora do escopo (possíveis evoluções)

- Sincronização automática com outros canais (iCal/API).
- Controle financeiro da venda externa (valor, forma de pagamento, comissão).
- Transformar uma venda externa em conta de passageiro (convite por e-mail).
- Histórico de quem liberou cada vaga (hoje fica registrado só quem registrou).

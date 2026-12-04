# Estudo — lista de passageiros (ANTT/ARTESP) e aprovação de agências (03/12/2026)

Pedido da autora: (1) o comprador de uma vaga deve ter RG e CPF, e esses dados
devem sair na lista do agente, que é a lista entregue à ARTESP/ANTT; antes da
viagem o agente reenvia a comprovação com a lista correta; (2) agências só
operam depois de aprovadas por um administrador, com comprovantes (ARTESP, ANTT,
Cadastur, documento do ônibus), num fluxo parecido com a aprovação de anúncios
de plataformas de hospedagem.

> Este estudo é de apoio ao protótipo acadêmico. **Não é parecer jurídico.** As
> fontes oficiais nem sempre trazem a lista completa e atual de exigências; os
> pontos marcados "confirmar" devem ser conferidos no órgão antes de uso real.

## 1. O que as fontes dizem

### 1.1 ANTT (viagens interestaduais — fretamento eventual/turístico)

- Cada viagem de fretamento eventual/turístico precisa de **licença de viagem**
  emitida no sistema da ANTT, informando origem, destino, datas, itinerário e a
  **relação de passageiros**, que acompanha o veículo.
- A relação deve ter **nome, ao menos um sobrenome, número do documento de
  identificação e órgão emissor** de todos os passageiros (segundo material
  citado em consulta pública da ARTESP sobre a regra da ANTT; confirmar no texto
  vigente da Resolução ANTT 4.777/2015).
- Alterações (troca de veículo, datas, cancelamento) são feitas no próprio
  sistema da ANTT; há limite para incluir/substituir passageiros na lista já
  programada (confirmar o limite vigente).
- Empresas precisam do **Termo de Autorização de Fretamento (TAF)**, pedido no
  SisHAB, com vigência de três anos. Há agências de viagem que detêm TAF.
- Veículos: **CRLV**, **Certificado de Segurança Veicular (CSV)** e **apólice de
  seguro de responsabilidade civil**.
- O CPF pode servir como documento de identificação; no bilhete eletrônico da
  ANTT há campos para documento de identificação e para CPF "se o passageiro
  tiver".

### 1.2 ARTESP (viagens intermunicipais no Estado de São Paulo)

- A empresa precisa de **registro de fretamento** na ARTESP (renovável; notícias
  de 2026 citam validade de cinco anos) e de veículos cadastrados (CRLV e anexos
  de engenheiro credenciado, segundo comunicado de 2022).
- Cada viagem eventual exige **comunicado de viagem** prévio com a **relação de
  passageiros** e identificação de quem está a bordo; a falta do documento pode
  levar à retenção do veículo (noticiado em 2024).
- Campos da relação em material de consulta pública: nome, ao menos um
  sobrenome e número do documento de identificação (confirmar a portaria
  vigente e o percentual de substituição).

### 1.3 Cadastur (Ministério do Turismo)

- Cadastro **obrigatório** para agências de turismo e transportadoras turísticas
  (Lei 11.771/2008), com validade de dois anos.

### 1.4 Plataformas de hospedagem (padrão de aprovação)

- O anfitrião **verifica a identidade** antes de publicar; anúncios e serviços
  podem passar por **revisão** com envio de documentos e licenças, com prazo para
  enviar e possibilidade de **reenviar** documento que não pôde ser analisado.
- Mudanças importantes podem gerar nova revisão. O selo de "verificado" indica
  que as informações enviadas foram conferidas, não uma garantia absoluta.

### 1.5 Ponto de atenção

Há disputa judicial sobre venda individual de assentos por plataformas em
regime de fretamento (caso envolvendo a ANTT e empresa ligada a aplicativo de
ônibus). O SIRE apenas organiza reservas da excursão da própria agência; a
regularidade do transporte continua sendo responsabilidade da agência e da
transportadora.

## 2. Decisões para o SIRE

### 2.1 Dados de quem viaja (EVO-RF-08, revisado)

| Viajante | Obrigatório |
| --- | --- |
| **Titular** (primeira vaga da conta na excursão = quem compra) | nome completo, nascimento, telefone, **RG com órgão emissor** e **CPF** |
| **Acompanhante** (demais vagas) | nome completo, nascimento e documento: **RG com órgão emissor** ou **CPF** |

- CPF validado pelos dígitos verificadores; números guardados sem pontuação.
- A mesma pessoa (mesmo RG ou mesmo CPF) não ocupa duas vagas da mesma excursão.
- Venda externa (UC19) passa a aceitar os mesmos dados; sem eles, o passageiro
  aparece como **pendente** na lista oficial.

### 2.2 Lista de passageiros para ANTT/ARTESP e reenvio da comprovação (EVO-RF-10)

- Nova tela do agente por excursão: **Lista ANTT/ARTESP**, com ordem, nome,
  documento e órgão emissor, CPF, nascimento, embarque e poltrona (reservas e
  vendas externas), indicando linhas **pendentes**. Exporta **CSV** (abre no
  Excel) e versão para impressão. O SIRE **não envia** nada aos órgãos: o agente
  usa a lista no sistema da ANTT ou da ARTESP.
- **Comprovação da viagem**: depois de obter a licença/comunicado, o agente
  registra no SIRE o órgão, o número da licença ou protocolo e o arquivo do
  comprovante. Só é possível registrar com a lista **completa**.
- O SIRE guarda uma "assinatura" da lista no momento do registro. Se a lista
  mudar depois (nova reserva, venda liberada, dado corrigido), a comprovação fica
  **desatualizada** e o agente precisa **reenviar** com a lista correta.

### 2.3 Aprovação de agências (EVO-RF-11), no estilo "verificação antes de publicar"

Estados da agência: **Em cadastro → Em análise → Aprovada**, com
**Correção solicitada** (volta para a agência) e **Reprovada**.

1. A agência se cadastra (nome, CNPJ, número Cadastur, responsável, contato e
   usuário de acesso do agente).
2. Envia os comprovantes (PDF, JPG ou PNG até 5 MB), com número e validade:
   **Cadastur** (obrigatório), **ANTT (TAF)** e/ou **ARTESP (registro)** — pelo
   menos um —, **documento do ônibus (CRLV)** (obrigatório); opcionais: CSV e
   apólice de seguro de responsabilidade civil.
3. Envia para análise. Enquanto não estiver aprovada, pode montar pacotes em
   rascunho, mas **não publica**.
4. O **Administrador** (novo ator) analisa cada documento (aceito/recusado com
   motivo) e aprova, pede correção ou reprova. Pedido de correção devolve a
   agência para reenvio.
5. Só pacotes de agências **aprovadas** aparecem no catálogo. As agências já
   existentes na demonstração são migradas como aprovadas.

Os arquivos ficam no banco (não ficam públicos) e só podem ser baixados pelo
agente da própria agência e pelo administrador.

## 3. Fora do escopo

- Integração automática com os sistemas da ANTT, ARTESP ou Cadastur.
- Validação dos documentos junto aos órgãos (o administrador confere manualmente).
- Controle de vencimento com avisos por e-mail.

## Fontes consultadas

- ANTT — Introdução ao fretamento regulado: https://www.gov.br/antt/pt-br/assuntos/passageiros/transportefretamento/introducao-ao-fretamento-regulado-pela-antt/
- ANTT — Guia de empresas (fretamento): https://www.gov.br/antt/pt-br/assuntos/passageiros/transportefretamento/FretamentoInterestadualEmpresas/
- ANTT — Obter Termo de Autorização de Fretamento: https://www.gov.br/pt-br/servicos/obter-termo-de-autorizacao-para-prestar-servico-de-transporte-rodoviario-coletivo-interestadual-e-internacional-de-passageiros-em-regime-de-fretamento
- ANTT — Habilitação de veículo: https://www.gov.br/pt-br/servicos/solicitar-habilitacao-de-veiculo-para-prestacao-do-servico-de-transporte-rodoviario-coletivo-interestadual-e-internacional-de-passageiros
- ANTT — Resolução 4.777/2015 (texto): https://www.legisweb.com.br/legislacao/?id=316689
- Diário do Transporte — ARTESP endurece regras do fretamento eventual (2024): https://diariodotransporte.com.br/2024/02/20/artesp-endurece-regras-para-o-fretamento-eventual-no-transporte-intermunicipal-de-passageiros/
- ALESP — ofício com minuta de portaria ARTESP (2021): https://www.al.sp.gov.br/spl/2021/11/Acessorio/1000420759_1000512986_Acessorio.pdf
- Diário do Transporte — documentos ARTESP para fretamento (2022): https://diariodotransporte.com.br/2022/04/18/artesp-divulga-relacao-de-documentos-necessarios-para-empresas-de-fretamento-intermunicipal/
- Lei 11.771/2008 (Cadastur): https://www.planalto.gov.br/ccivil_03/_ato2007-2010/2008/lei/l11771compilado.htm
- Cadastur (gov.br): https://www.gov.br/conecta/catalogo/apis/cadastur-cadastro-de-prestadores-de-servicos-turisticos
- Airbnb — verificação de identidade: https://www.airbnb.com/help/article/1237
- Airbnb — revisão de serviços e experiências: https://www.airbnb.com/help/article/3937
- Airbnb — verificação de localização do anúncio: https://www.airbnb.com/help/article/3776
- TRF5 — decisão sobre TAF e venda por plataforma: https://www.migalhas.com.br/arquivos/2024/3/C863103EF355C3_TRF5autorizaempresadeonibusare.pdf

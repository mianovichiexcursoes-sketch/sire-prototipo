# Banco de dados do SIRE — situação em 04/12/2026

Gerado a partir dos models (`sire/models.py`) e das migrations 0001–0013.
A baseline ER-SIRE 2.1 tinha seis entidades (Figura 4 da Documentação de
Desenvolvimento); as tabelas marcadas "extensão" vieram depois, a pedido da
autora, e preservam a baseline. A revisão consolidada apresenta as extensões também nos apêndices da monografia.

## Tabelas

| Tabela | Model | Origem | Campos principais | Restrições |
| --- | --- | --- | --- | --- |
| `auth_user` | User (Django) | baseline | username, nome, e-mail, senha (hash), `is_staff` (= Administrador) | do Django |
| `sire_perfil_usuario` | PerfilUsuario | baseline (+0005) | usuario_id (1:1), tipo PASSAGEIRO/AGENTE, agencia_id (nulo para passageiro), data_nascimento | `perfil_agencia_compativel` |
| `sire_agencia` | Agencia | baseline (+0013) | nome; **status** EM_CADASTRO/EM_ANALISE/CORRECAO/APROVADA/REPROVADA; cnpj, cadastur, responsavel, telefone, email; enviada_em, analisada_em, analisada_por_id → auth_user, parecer | `agencia_cnpj_unico` (quando preenchido) |
| `sire_excursao` | Excursao | baseline (+0006/0007/0008/0010) | titulo, destino, tipo_pacote, categoria, descricao, roteiro, inclusos, data_saida, data_retorno, valor, capacidade, status, agencia_id, modelo_onibus_id | `capacidade_positiva`, `valor_nao_negativo`, `status_excursao_valido` |
| `sire_ponto_embarque` | PontoEmbarque | baseline | excursao_id, local, horario | — |
| `sire_reserva` | Reserva | baseline (+0009/0011/0012) | passageiro_id, excursao_id, ponto_embarque_id, assento_id (1:1), data_reserva; viajante: nome_viajante, nascimento_viajante, telefone_viajante, **titular**, **rg_numero**, **rg_orgao**, **cpf** | `reserva_rg_unico_por_excursao`, `reserva_cpf_unico_por_excursao`, `um_titular_por_conta_e_excursao` |
| `sire_foto_excursao` | FotoExcursao | extensão (0007) | excursao_id, drive_id, criada_em | — |
| `sire_assento` | Assento | extensão (0009/0010) | excursao_id, numero, andar | `assento_unico_por_excursao`, `assento_numero_positivo` |
| `sire_modelo_onibus` | ModeloOnibus | extensão (0010) | agencia_id, nome, poltronas_andar_1, poltronas_andar_2 | `modelo_onibus_unico` |
| `sire_local_embarque` | LocalEmbarque | extensão (0010) | agencia_id, nome, referencia | `local_embarque_unico` |
| `sire_venda_externa` | VendaExterna | extensão (0010, +0012) | excursao_id, nome_passageiro, observacao, **nascimento, rg_numero, rg_orgao, cpf**, ponto_embarque_id, assento_id (1:1), registrada_por_id, registrada_em | assento 1:1 |
| `sire_favorito` | Favorito | extensão (0011) | usuario_id, excursao_id, criado_em | `favorito_unico` |
| `sire_comprovante_agencia` | ComprovanteAgencia | extensão (0013) | agencia_id, tipo CADASTUR/ANTT/ARTESP/CRLV/CSV/SEGURO, numero, validade, situacao PENDENTE/ACEITO/RECUSADO, motivo, enviado_em, arquivo (binário), nome_arquivo, tipo_arquivo | — |
| `sire_comprovacao_viagem` | ComprovacaoViagem | extensão (0013) | excursao_id (1:1), orgao ANTT/ARTESP, numero, assinatura_lista (SHA-256), passageiros_na_lista, enviada_em, enviada_por_id, arquivo, nome_arquivo, tipo_arquivo | 1:1 por excursão |

Dados derivados (não gravados): vagas disponíveis = capacidade − (reservas +
vendas externas); situação da comprovação (pendente, em dia, desatualizada) =
comparação entre `assinatura_lista` e a lista atual.

## Migrations da extensão

| Migration | O que faz |
| --- | --- |
| 0011_viajantes_favoritos | Campos do viajante em Reserva; tabela sire_favorito. |
| 0012_documentos_viajante | Troca documento único por RG + órgão + CPF; marca o titular (1ª reserva de cada conta por excursão); converte os dados antigos; documentos na venda externa. |
| 0013_aprovacao_agencias_e_lista_oficial | Situação e dados cadastrais da agência (existentes ficam APROVADA); comprovantes da agência; comprovação da viagem. |

## Diagrama (entidades e relacionamentos)

```mermaid
erDiagram
    User |o--o{ Agencia : "analisada_por"
    Agencia ||--o{ ComprovanteAgencia : "agencia"
    User ||--o| PerfilUsuario : "usuario"
    Agencia |o--o{ PerfilUsuario : "agencia"
    Agencia ||--o{ Excursao : "agencia"
    ModeloOnibus |o--o{ Excursao : "modelo_onibus"
    Agencia ||--o{ ModeloOnibus : "agencia"
    Agencia ||--o{ LocalEmbarque : "agencia"
    Excursao ||--o{ PontoEmbarque : "excursao"
    Excursao ||--o{ Assento : "excursao"
    User ||--o{ Reserva : "passageiro"
    Excursao ||--o{ Reserva : "excursao"
    PontoEmbarque ||--o{ Reserva : "ponto_embarque"
    Assento |o--o| Reserva : "assento"
    Excursao ||--o{ VendaExterna : "excursao"
    PontoEmbarque |o--o{ VendaExterna : "ponto_embarque"
    Assento |o--o| VendaExterna : "assento"
    User |o--o{ VendaExterna : "registrada_por"
    Excursao ||--o{ FotoExcursao : "excursao"
    User ||--o{ Favorito : "usuario"
    Excursao ||--o{ Favorito : "excursao"
    Excursao ||--o| ComprovacaoViagem : "excursao"
    User |o--o{ ComprovacaoViagem : "enviada_por"
```

## Privacidade

- RG e CPF ficam só com números; o passageiro vê mascarado, a agência vê
  completo na lista de passageiros e na lista ANTT/ARTESP.
- Comprovantes e licenças ficam no banco (não em pasta pública) e só são
  baixados pela própria agência e pelo Administrador, como anexo, com
  `X-Content-Type-Options: nosniff` e `Cache-Control: no-store`.
- Arquivos aceitos: PDF, JPG ou PNG até 5 MB, conferidos pelo conteúdo.

## Consolidação documental — 08/12/2026

As 23 associações declaradas nos models da versão 720dc3e estão representadas acima, incluindo autoria opcional, agência opcional no perfil e envio de comprovação. A estrutura é apresentada também em quatro vistas relacionais e quatro vistas de classes, com tipos e referências, no Apêndice H da monografia. ArquivoPrivado é abstrato; User é simplificado. O contador de recuperação e a autorização do Django não criam novas entidades de domínio.

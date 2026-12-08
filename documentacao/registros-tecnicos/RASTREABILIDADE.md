# Rastreabilidade — ER-SIRE 2.1

> Situação atual: consulte a [consolidação documental de 08/12](../consolidacao-2026-12-08/README.md) e a [matriz vigente](../consolidacao-2026-12-08/MATRIZ_ATUAL.md). O conteúdo abaixo preserva a auditoria ou o registro histórico.


Fontes originais consultadas em 20/10/2026, sem alteração:

- [Guia de Implementação](https://docs.google.com/document/d/1QzjUnoxF9MBukMQEexTuzK1O16czpMIParG5QgSab8U/edit).
- [Documentação de Desenvolvimento](https://docs.google.com/document/d/19U5JhTHfk8IbvWfdAAUg8Z81fwQ8wsji6m4vxTN9Ed8/edit).
- [Especificação de Casos de Uso](https://docs.google.com/document/d/1h5T8l9PPBGralJYaTqjG0K-czRBrGok6tzWRCHenWOY/edit).

A documentação de desenvolvimento consultada já registrava versão documental
2.4. Isso não substitui a baseline de requisitos ER-SIRE 2.1. O histórico da
conversa sobre revisão de diagramas e o arquivo de continuidade foram usados
para confirmar as decisões. As imagens corrigidas não foram localizadas como
arquivos individuais nesta execução; não se declara nova revisão visual delas.
Os campos e relacionamentos foram conferidos pelo mapeamento do guia original.

Todas as funções abaixo estão em `sire/views.py`, salvo indicação. As rotas
estão em `sire/urls.py`, os forms em `sire/forms.py` e os templates na pasta
`sire/templates/sire/`.

| UC | Requisitos | Função / componente | Template | VF |
| --- | --- | --- | --- | --- |
| UC01 Cadastrar passageiro | RF001, RF003 | cadastro_passageiro; CadastroPassageiroForm | cadastro_passageiro.html | VF01, VF02 |
| UC02 Autenticar usuário | RF002–RF003 | LoginView com LoginSireForm e LogoutView do Django; exigir_perfil | login.html; base.html | VF03 |
| UC03 Consultar catálogo | RF012 | catalogo | catalogo.html | VF09 |
| UC04 Pesquisar excursões | RF013 | buscar_excursoes | catalogo.html | VF09 |
| UC05 Consultar detalhes | RF015, RF023 | detalhe_excursao; Excursao.calcular_disponibilidade | detalhe_excursao.html | VF10 |
| UC06 Cadastrar excursão | RF004–RF005, RF010 | cadastrar_excursao; ExcursaoForm | excursao_form.html | VF04 |
| UC07 Editar excursão | RF006 | editar_excursao; Excursao.clean | excursao_form.html | VF05; capacidade |
| UC08 Cadastrar ponto de embarque | RF007 | cadastrar_ponto_embarque; PontoEmbarqueForm | ponto_embarque_form.html | VF06 |
| UC09 Publicar excursão | RF010–RF011 | publicar_excursao; Excursao.pode_publicar | agente_excursoes.html (POST) | VF07–VF08 |
| UC10 Realizar reserva | RF016, RF023 | realizar_reserva; Reserva.clean | detalhe_excursao.html | VF11–VF13 |
| UC11 Selecionar ponto de embarque | RF017 | ReservaForm; validação em Reserva.clean; incluído em UC10 | detalhe_excursao.html | VF11–VF12 |
| UC12 Consultar minhas reservas | RF019 | minhas_reservas | minhas_reservas.html | VF14 |
| UC13 Consultar reservas da excursão | RF020 | reservas_excursao | reservas_excursao.html | VF15 |
| UC14 Consultar passageiros da excursão | RF021 | passageiros_excursao | passageiros_excursao.html | VF16 |

`agente_excursoes` organiza o acesso aos UC06–UC09 e UC13–UC14; não representa
um novo caso de uso. Não existe página independente para UC11.

## Seis entidades e persistência

| Entidade | Model | Tabela | Migração |
| --- | --- | --- | --- |
| Usuario | django.contrib.auth.models.User | auth_user | internas do Django |
| Agencia | Agencia | sire_agencia | 0001_initial |
| PerfilUsuario | PerfilUsuario | sire_perfil_usuario | 0001_initial |
| Excursao | Excursao | sire_excursao | 0002_excursao |
| PontoEmbarque | PontoEmbarque | sire_ponto_embarque | 0003_pontoembarque |
| Reserva | Reserva | sire_reserva | 0004_reserva |

`usuario` no perfil é OneToOne. `agencia_id` é nullable; a validação e uma
restrição de integridade exigem agência para AGENTE e ausência para PASSAGEIRO.
Não foram adicionados campos às entidades além dos previstos no guia.
Restrições de valor, capacidade e status reforçam regras sobre os campos
existentes. Tabelas internas do framework não constituem entidades do domínio.

## Onde localizar as regras

- RN001–RN002: PerfilUsuario.clean, restrição perfil_agencia_compativel e FK de Excursao.
- RN003/RN014: exigir_perfil e get_object_or_404 com filtro de agência nas views privadas.
- RN004: default de Excursao.status e ausência de status no ExcursaoForm.
- RN005: filtro PUBLICADA em catálogo, pesquisa, detalhes e reserva.
- RN006: Excursao.pode_publicar e publicar_excursao, somente POST.
- RN007–RN008: FKs de Reserva, ReservaForm limitado à excursão e Reserva.clean.
- RN009–RN012: capacidade positiva, calcular_disponibilidade e reserva transacional.
- RN011 na edição: Excursao.clean executado pelo ModelForm dentro da transação.
- RN013: Reserva.objects.filter(passageiro=request.user) em minhas_reservas.

## Como ler o fluxo de reserva

1. `login_required` exige autenticação; `exigir_perfil` exige PASSAGEIRO.
2. A excursão é buscada com status PUBLICADA.
3. O form só aceita um ponto contido no queryset dessa excursão.
4. No POST válido, `transaction.atomic()` inicia a transação IMMEDIATE.
5. A excursão é relida; `Reserva.full_clean()` confirma perfil, publicação,
   pertencimento do ponto e disponibilidade atual.
6. `Reserva.save()` grava uma reserva; a transação confirma a gravação.
7. A próxima contagem já inclui essa reserva. O passageiro é redirecionado para
   Minhas reservas com mensagem de sucesso.

Não há camada de services/repositories ou alteração dos diagramas aprovados.

## Evolução dos filtros (26/11/2026)

Extensão do catálogo, sem substituir ER-SIRE 2.1: CAT-RF-01 (RF013/RF014) → UC03/UC04 → `FiltroCatalogoForm`, `catalogo`, `buscar_excursoes`, `grupos_destinos`, `catalogo.html` → CAT-VF-01 e `test_filtros_destinos.py`. CAT-RF-05 (padronização no cadastro) → UC06/UC07 → `ExcursaoForm.clean_destino`, `destinos.py`, `excursao_form.html` → CAT-VF-07 e teste de cadastro. Sem mudança de esquema. Tipo de pacote: bate e volta ou com hospedagem; sem filtro de duração. O tutorial destaca o seletor, não todo o formulário. Evidências históricas em vídeo não foram alteradas.

## Proposta de evolução: categorias, faixa de preço e apresentação do SIRE (26/11/2026)

CAT-RF-01 (extensão de RF013/RF014) → UC03/UC04 → categoria, preço mínimo e máximo inclusivos; destino, período de saída e tipo de pacote em destaque; categoria e filtros adicionais recolhidos → `FiltroCatalogoForm`, `catalogo`, `catalogo.html`, `filtro-preco.js`, `test_filtros_destinos.py`. CAT-RF-06 (novo complemento) → UC06/UC07/UC05 → categoria principal opcional no cadastro/edição/ficha → `Excursao.categoria`, `ExcursaoForm`, migration 0008. Legados permanecem sem classificação até edição autorizada. Seção Por que o SIRE? é conteúdo informativo, não caso de uso independente. Preserva a baseline e os vídeos históricos. Aprovação e publicação dependem dos testes e da integração da PR.

## Extensão EVO-RF-04 — mapa de assentos (03/12/2026)

Extensão posterior à baseline ER-SIRE 2.1, a pedido da autora, sem alterar os
UC01–UC14 (só notas de extensão na Especificação de Casos de Uso). A
monografia não foi alterada.

| UC | Requisito | Função / componente | Template | Verificação |
| --- | --- | --- | --- | --- |
| UC15 Cadastrar mapa de assentos | EVO-RF-04 | `mapa_assentos`; `Assento` | `mapa_assentos.html`, `_onibus.html` | AS-VF-01 a AS-VF-05 (`sire/tests/test_assentos.py`) |
| UC16 Selecionar assento («include» em UC10 quando há mapa) | EVO-RF-04 | `ReservaForm` (campo `assento`); `Reserva.clean`; `realizar_reserva` | `detalhe_excursao.html`, `_onibus.html` | AS-VF-06 a AS-VF-10 |

- Persistência: migration `0009_assentos_onibus` cria `Assento` (`sire_assento`:
  excursão + número único por excursão) e acrescenta `Reserva.assento`
  (OneToOne opcional). O OneToOne garante no banco que a mesma poltrona não fica
  em duas reservas; a linha da excursão continua bloqueada com
  `select_for_update()` durante a reserva.
- Excursão sem mapa: a reserva continua por vaga, sem poltrona (baseline).
- O mapa só é criado antes da primeira reserva e com a capacidade da excursão
  (até 80); a capacidade não muda enquanto houver mapa; o mapa só é removido se
  nenhuma reserva tiver poltrona.
- Concorrência: AS-VF-10 (5 passageiros disputando a mesma poltrona) roda no
  CI em PostgreSQL ("Testes em PostgreSQL (com concorrência)").


## Cadastros do agente: ônibus, embarques e vendas externas (03/12/2026)

Extensão posterior à baseline, a pedido da autora. A monografia não foi alterada.
Estudo de apoio: [ESTUDO_VENDAS_EXTERNAS.md](ESTUDO_VENDAS_EXTERNAS.md).

| UC | Requisito | Função / componente | Template | Verificação |
| --- | --- | --- | --- | --- |
| UC15 Definir o ônibus do pacote (revisado) | EVO-RF-04 | `mapa_assentos`; `criar_assentos`; `EscolherOnibusForm` | `mapa_assentos.html`, `_onibus.html` | `test_assentos.MapaDoAgente` |
| UC17 Cadastrar modelo de ônibus | EVO-RF-05 | `modelos_onibus`; `ModeloOnibus`; `garantir_modelos_padrao` | `modelos_onibus.html` | `test_cadastros_agente.ModelosDeOnibus` |
| UC18 Cadastrar local de embarque | EVO-RF-06 | `locais_embarque`; `LocalEmbarque`; `PontoEmbarqueForm` | `locais_embarque.html`, `ponto_embarque_form.html` | `test_cadastros_agente.LocaisDeEmbarque` |
| UC19 Registrar venda externa | EVO-RF-07 | `vendas_externas`; `VendaExterna`; `Excursao.vagas_ocupadas` | `vendas_externas.html` | `test_cadastros_agente.VendasExternas` |
| Regra: agente só visualiza | RN de extensão | `realizar_reserva` (`exigir_perfil` PASSAGEIRO) | `detalhe_excursao.html` (aviso) | `test_cadastros_agente.AgenteSoVisualiza` |

- Migration `0010_cadastros_agente`: tabelas `sire_modelo_onibus`,
  `sire_local_embarque`, `sire_venda_externa`; campos `Excursao.modelo_onibus` e
  `Assento.andar`.
- Disponibilidade = capacidade − (reservas + vendas externas). Venda externa e
  reserva disputam a vaga com a mesma trava (`select_for_update`) e a poltrona
  com restrição OneToOne no banco.
- Double Deck: poltronas do andar inferior numeradas primeiro; o superior
  continua a numeração.
- `carregar_portfolio` usa o modelo "Ônibus 46 lugares" e associa os mapas já
  existentes ao modelo, sem recriar poltronas.

## Viajante por vaga, favoritos e Minha conta (03/12/2026)

| UC | Requisito | Função / componente | Template | Verificação |
| --- | --- | --- | --- | --- |
| UC10 Realizar reserva (estendido) | EVO-RF-08 | `ReservaForm` (dados do viajante); `Reserva.clean`; restrições `reserva_rg_unico_por_excursao` e `reserva_cpf_unico_por_excursao` (desde a 0012) | `detalhe_excursao.html` | `test_viajantes_favoritos.DadosDoViajante`; `test_cenarios_vf` |
| UC12 Consultar minhas reservas (em Minha conta) | EVO-RF-08 | `minhas_reservas`; `Reserva.rg_mascarado` / `cpf_mascarado` (desde a 0012) | `minhas_reservas.html`, `_conta_menu.html` | `AbasDaConta`; `DadosDoViajante` |
| UC14 Consultar passageiros (lista de embarque) | EVO-RF-08 | `passageiros_excursao` | `passageiros_excursao.html` | `DadosDoViajante.test_agente_ve_lista_de_embarque_completa` |
| UC20 Favoritar excursão | EVO-RF-09 | `alternar_favorito`; `favoritos`; `Favorito`; `sire.contexto.favoritos` | `_coracao.html`, `favoritos.html` | `test_viajantes_favoritos.Favoritos` |

- Migration `0011_viajantes_favoritos`.
- Revisado em 03/12/2026 pela seção seguinte: o documento único deu lugar a
  RG + órgão emissor + CPF (migration 0012).
- Privacidade: o documento é guardado só com números; o passageiro vê o
  documento mascarado; a agência vê completo na lista de embarque. O aviso de
  privacidade foi atualizado. Na demonstração, usar somente dados fictícios.

## Lista ANTT/ARTESP e aprovação de agências (03/12/2026)

Extensão posterior à baseline, a pedido da autora. A monografia e a apresentação
não foram alteradas. Estudo de apoio (fontes e decisões):
[ESTUDO_REGULATORIO_E_APROVACAO.md](ESTUDO_REGULATORIO_E_APROVACAO.md).

| UC | Requisito | Função / componente | Template | Verificação |
| --- | --- | --- | --- | --- |
| UC10 Realizar reserva (revisado) | EVO-RF-08 rev. | `ReservaForm(titular=...)`; `validar_documentos`; `documento_ja_usado`; `Reserva.clean` | `detalhe_excursao.html` | `test_viajantes_favoritos.DadosDoViajante` |
| UC12 Consultar minhas reservas (revisado) | EVO-RF-08 rev. | `minhas_reservas`; `Reserva.dados_incompletos` | `minhas_reservas.html` | `CompletarDadosDoViajante` |
| UC25 Completar dados do viajante | EVO-RF-10 | `dados_viajante`; `DadosViajanteForm` | `dados_viajante.html` | `test_lista_e_aprovacao.CompletarDadosDoViajante` |
| UC26 Emitir lista ANTT/ARTESP | EVO-RF-10 | `views_aprovacao.lista_oficial_view`, `lista_oficial_csv`; módulo `sire/lista_oficial.py` | `lista_oficial.html` | `test_lista_e_aprovacao.ListaOficial` |
| UC27 Registrar comprovação da viagem | EVO-RF-10 | `lista_oficial_view` (POST); `ComprovacaoViagem`; `ComprovacaoViagemForm`; `baixar_comprovacao` | `lista_oficial.html` | `ListaOficial.test_comprovacao_fica_desatualizada_quando_a_lista_muda` |
| UC19 Registrar venda externa (revisado) | EVO-RF-07/10 | `VendaExternaForm` (nascimento, RG, órgão, CPF) | `vendas_externas.html` | `test_cadastros_agente.VendasExternas` |
| UC28 Cadastrar agência | EVO-RF-11 | `cadastro_agencia`; `CadastroAgenciaForm`; `cnpj_valido` | `cadastro_agencia.html` | `CadastroEAprovacaoDeAgencia.test_cnpj_invalido_ou_repetido` |
| UC29 Enviar comprovantes da agência | EVO-RF-11 | `verificacao_agencia`; `ComprovanteAgencia`; `ComprovanteAgenciaForm`; `Agencia.pendencias_envio` | `verificacao_agencia.html` | `CadastroEAprovacaoDeAgencia.test_fluxo_completo_cadastro_analise_correcao_e_aprovacao` |
| UC30 Analisar agência (Administrador) | EVO-RF-11 | `adm_agencias`; `adm_agencia`; `AnaliseAgenciaForm`; `exigir_administrador` | `adm_agencias.html`, `adm_agencia.html` | idem; `test_so_administrador_analisa_e_cada_agencia_baixa_os_seus` |
| UC09 Publicar excursão (revisado) | EVO-RF-11 | `publicar_excursao` exige `agencia.aprovada` | `agente_excursoes.html` | idem |
| UC03–UC05 Catálogo (revisado) | EVO-RF-11 | filtros `agencia__status=APROVADA` | `catalogo.html` | `test_catalogo_esconde_agencia_nao_aprovada` |

Numeração: UC25–UC30 foram escolhidos para não colidir com os UC21–UC24
propostos nas PRs nº 85 e 86 (fluxo de pedidos com aprovação), que estão
abertas e **não** fazem parte do site publicado. Essas PRs partem do commit
d261da3 e usam migrations 0011/0012 diferentes das que estão em produção
(0011_viajantes_favoritos); precisam ser refeitas sobre esta versão antes de
qualquer integração.

Banco de dados (dicionário completo em [BANCO_DE_DADOS.md](BANCO_DE_DADOS.md)):

- Migration `0012_documentos_viajante`: `Reserva` ganha `titular`, `rg_numero`,
  `rg_orgao`, `cpf` (os antigos `documento_tipo`/`documento_numero` são
  convertidos e removidos); restrições `reserva_rg_unico_por_excursao`,
  `reserva_cpf_unico_por_excursao` e `um_titular_por_conta_e_excursao`;
  `VendaExterna` ganha `nascimento`, `rg_numero`, `rg_orgao`, `cpf`.
- Migration `0013_aprovacao_agencias_e_lista_oficial`: `Agencia` ganha `status`,
  `cnpj` (restrição `agencia_cnpj_unico` quando preenchido), `cadastur`, `responsavel`, `telefone`, `email`, `enviada_em`,
  `analisada_em`, `analisada_por`, `parecer` (agências já existentes ficam
  APROVADA); novas tabelas `sire_comprovante_agencia` e
  `sire_comprovacao_viagem` (arquivos guardados no banco, fora da área pública).
- Novo ator **Administrador** = usuário `is_staff` (comando
  `criar_administrador`, senha só por variável de ambiente `SIRE_ADMIN_SENHA`).

### EVO-RES-01 — Consulta de reservas recentes (03/12/2026)
Extensão posterior à entrega da monografia, relacionada ao UC13, sem alteração da baseline. Requisito, critérios e roteiro: [EVOLUCAO_RESERVAS_RECENTES_20261203.md](EVOLUCAO_RESERVAS_RECENTES_20261203.md). Testes: `sire/tests/test_reservas_recentes.py`.

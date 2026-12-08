# Auditoria do SIRE publicado versus requisitos, casos de uso e diagramas

> Situação atual: consulte a [consolidação documental de 08/12](../consolidacao-2026-12-08/README.md) e a [matriz vigente](../consolidacao-2026-12-08/MATRIZ_ATUAL.md). O conteúdo abaixo preserva a auditoria ou o registro histórico.


**Data:** 08/12/2026, America/Sao_Paulo. **Conclusão: a cobertura documental ainda é parcial.** As funcionalidades não estão ausentes de toda a documentação, mas os requisitos, casos de uso, modelos e registros não formam ainda uma versão atual única e inequívoca.

## Fonte executável confirmada

O Render confirmou o serviço sire-demo na branch `etapa/postgresql-windows`, deploy `dep-dc93qo7avr4c73bvmc8g`, estado `live`, commit **720dc3e31bbf0db343ed66758dce565bcb1656d8**. A referência dessa branch no GitHub coincide. A main documental consultada é **d9267f45a78779ab85a30de5a1684e5a0158f3df**.

A correção CSV de **5f2a5292a9c870bcca651f6d17924d961832ab12** está em outra branch. Seu resultado local não comprova proteção da exportação atualmente servida pelo Render.

A inspeção estática utilizou arquivos do commit fixado, por `git show`, para não incorporar as alterações locais do exportador e de um teste que existem na pasta de trabalho. Foram inventariadas **46 rotas do SIRE e 13 models concretos do aplicativo**, além do User do Django. O Admin do Django é uma superfície técnica adicional.

## Navegação realizada

Na demonstração online foram observados catálogo, login, coração e lista de favoritos, Minha conta/Minhas reservas, detalhe de excursão lotada, detalhe com vagas e formulário de reserva com RG, órgão emissor e CPF. No perfil Agente, foram observados lista de excursões, formulário de nova excursão, modelos de ônibus, locais de embarque, verificação da agência, últimas reservas e lista ANTT/ARTESP, incluindo controles CSV e impressão. O tutorial contextual apareceu nos dois perfis.

A navegação não confirmou operações de gravação: não foram criadas reservas, contas, favoritos ou comprovantes, nem foram alteradas senhas, agências ou implantações. A inspeção do Administrador, de exclusões e de respostas dependentes de dados ocorreu pelo código, templates e documentação, sem login de administrador ou novos testes funcionais. O estado live não é aceite completo. Não há afirmação de auditoria de segurança nesta rodada.

## Materiais oficiais confrontados

- [Requisitos](../03-requisitos.pdf): RF-01–RF-23, RNF/RD/RN e adendos.
- [Casos de uso](../04-casos-de-uso.pdf): UC01–UC20, UC25–UC30, notas e propostas.
- [Documentação de desenvolvimento](../02-documentacao-desenvolvimento.pdf): seções 3, 4 e adendos.
- [Especificação complementar de catálogo](../06-especificacao-catalogo-ficha.pdf): CAT-RF/CAT-RNF e backlog.
- [Monografia](../01-monografia-em-revisao.pdf): figuras do recorte original e apêndices.
- Diagramas separados: [casos de uso](../10-diagrama-casos-de-uso.pdf), [classes](../11-diagrama-classes.pdf), [relacional](../12-modelo-relacional.pdf). Os três foram abertos e inspecionados visualmente.
- Código e registros da versão publicada: [árvore fixada](https://github.com/mianovichiexcursoes-sketch/sire-prototipo/tree/720dc3e31bbf0db343ed66758dce565bcb1656d8), em especial sire/urls.py, models.py, forms.py, views.py, views_aprovacao.py, templates, docs/RASTREABILIDADE.md e docs/BANCO_DE_DADOS.md.

As revisões nativas consultadas estão identificadas em [fontes-e-limites.json](fontes-e-limites.json). Nenhuma orientação de professor foi acrescentada ou presumida.

## Cobertura por conjunto de funcionalidades

| Funcionalidade existente | Requisitos | Casos de uso | Modelagem e avaliação |
| --- | --- | --- | --- |
| Cadastro, login e acesso por perfil | RF-01–03 e RNF-01–03; campos posteriores aparecem de modo disperso. | UC01/02 com notas de e-mail, nascimento, privacidade e variação de maiúsculas. | Recorte original aparece nos diagramas; novos campos e regras precisam de versão atual. |
| Recuperar acesso por código, consultar código e trocar senha | Necessidade reconhecida em registros, sem especificação completa correspondente no documento principal de requisitos. | Apenas notas complementares em UC01/02; não há fluxos completos próprios nesses materiais. | Falta tornar explícitos critérios, exceções, contas compartilhadas e vínculo de verificação. Não exige nova tabela para código. |
| Recuperação por e-mail | Código implementa fluxo condicionado à configuração. | Sem caso completo atual; não se deve declarar envio real disponível apenas porque a rota existe. | Registrar condição de ativação, resposta neutra, limites e evidência de envio. |
| Minha conta e abas | Notas nos casos e registros; consulta dos dados da conta não está claramente alocada no requisito principal. | UC12 estendido cobre reservas; notas citam abas. | Consolidar consulta de dados, navegação e limitações; cada aba/botão não exige UC independente. |
| Catálogo, filtros, categorias, faixa de preço e destinos | RF-12–15 e CAT-RF-01/05/06, detalhados no complemento. | UC03–05 com extensões. | Há cobertura funcional; atualizar inventário de campos e rastreabilidade da versão atual. |
| Por que o SIRE?, marca e tutorial | Seção informativa e CAT-RNF-01/02; EVO-USO-01 e TUT nos registros. | A seção informativa não é objetivo transacional independente. | Consolidar requisitos de ajuda/acessibilidade e cenários; não criar um UC por botão. |
| Cadastrar, editar e publicar excursão e embarques | RF-04–11; CAT-RF-02/05/06. | UC06–09 com notas. | Cobertura existente; os identificadores usados pela matriz técnica divergem dos rótulos atuais da ER. |
| Descrição, roteiro, inclusos e fotos | CAT-RF-02–04, especificação complementar. | UC05/06/07, incluindo fotos após salvar. | FotoExcursao não aparece no diagrama de classes/relacional original; existe no dicionário técnico atual. |
| Reserva, disponibilidade e consulta | RF-16/17/19–21/23 e extensões. | UC10–14. | Modelo original não incorpora vendas externas, assento, dados de viajante ou aprovação da agência. |
| Ônibus e mapa de assentos | EVO-RF-04/05 aparecem resumidos no adendo da ER e detalhados em outros materiais. | UC15–17. | Falta diagrama de UC/classe atual no volume; há relações no Mermaid do banco. |
| Locais de embarque reutilizáveis | EVO-RF-06 no adendo. | UC18 e extensão de UC08. | LocalEmbarque ausente dos desenhos originais; há dicionário técnico. |
| Venda externa e liberação | EVO-RF-07 no adendo. | UC19. | VendaExterna e ocupação de capacidade precisam constar na representação atual. |
| Favoritos com coração | EVO-RF-09 aparece no desenvolvimento e registros; **não consta como requisito consolidado na ER principal**. | **UC20 Favoritar excursão** detalhado; há colisão do mesmo número em outro adendo. | Favorito existe no código e Mermaid do banco; não aparece nas figuras originais. |
| Dados por viajante, CPF/RG e edição | EVO-RF-08 e parte de EVO-RF-10 aparecem em desenvolvimento/casos; **faltam na ER principal**. | UC10 estendido e UC25. | Novo estado de Reserva e VendaExterna não está representado integralmente nas figuras originais. |
| Lista de passageiros, CSV, impressão e comprovação da viagem | EVO-RF-10 no desenvolvimento; **ausente como RF completo na ER principal**, embora o adendo CSV remeta a UC26. | UC26 e UC27 detalhados. | ComprovacaoViagem ausente das figuras originais; adendo da proteção CSV refere-se a código não implantado. |
| Cadastro, comprovantes e análise de agências | EVO-RF-11 no desenvolvimento; **ausente como RF completo na ER principal**. | UC28–30 e ator Administrador descritos. | Administrador e ComprovanteAgencia faltam no desenho de UC/classes original. |
| Últimas reservas com filtro e paginação | EVO-RES-RF-01 no adendo. | Nomeado UC20 em um adendo e, depois, tratado como extensão do UC13. | Resolver identificador e ligação sem inventar nova função. |
| Admin interno Django | Pré-cadastro técnico, diferente da tela de análise de agências. | Não deve ser confundido com UC30 ou descrito como gestão total de reservas. | Delimitar na arquitetura e no manual; não é uma tela comercial equivalente a Airbnb. |

A [matriz de todas as rotas](matriz-rotas.md) permite localizar cada entrada inventariada, inclusive auxiliares de imagens, arquivos privados e autenticação.

## Achados com correção proposta

### AUD-01 — Requisitos atuais incompletos na ER principal — prioridade alta

**Documento/seção:** Requisitos, adendo “Especificação de requisitos pós-entrega”; Desenvolvimento, adendo da versão publicada de 04/12.

**Trecho atual:** o adendo principal identifica d261da3 e enumera EVO-RF-04–07 e EVO-RES-RF-01, mas não consolida EVO-RF-08–11. O desenvolvimento já descreve esses requisitos e o código live 720dc3e os implementa.

**Fonte:** views de favoritos, dados do viajante e aprovação; UC20 e UC25–30; Render/Git; adendo do desenvolvimento.

**Redação/ação proposta:** “O inventário vigente considera a implementação publicada 720dc3e. Além dos requisitos anteriores, incorpora os requisitos já identificados nos registros como EVO-RF-08 — dados do viajante, EVO-RF-09 — favoritos, EVO-RF-10 — lista/comprovação e EVO-RF-11 — cadastro/análise de agências.” Em seguida, trazer os comportamentos, critérios e exceções para a ER, vinculando-os aos UC e testes existentes. Isso regulariza documentação de implementação já ocorrida; não deve ser narrado como especificação anterior ao código.

### AUD-02 — UC20 identifica duas funções — prioridade alta

**Documento/seção:** Casos de uso, seção 3 e seção 7/adendo de 03/12; Desenvolvimento e matriz de rastreabilidade.

**Trechos atuais:** “UC20 – Favoritar excursão” e “UC20 — Consultar reservas recentes”. A nota de 04/12 reconhece a colisão e trata últimas reservas como extensão do UC13.

**Fonte:** rotas favoritos e reservas_recentes_agencia; ambos os trechos do documento.

**Redação/ação proposta:** “Nesta versão, UC20 identifica Favoritar excursão. A consulta geral de últimas reservas atende EVO-RES-RF-01 como extensão de consulta da agência relacionada ao UC13; a referência UC20 no adendo de 03/12 é histórica e não é um segundo identificador vigente.” Criar equivalência explícita nas matrizes, sem apagar o registro de origem ou renumerar a baseline.

### AUD-03 — Reutilização de identificadores EVO — prioridade alta

**Documento/seção:** Especificação complementar, seção 6/backlog; adendos atuais da ER, desenvolvimento e UC17/UC18.

**Trechos atuais:** EVO-RF-05 é “Informar e validar CPF” no backlog e “Cadastro de modelos de ônibus” no incremento vigente; EVO-RF-06 é pagamento no backlog e locais de embarque na versão implementada. O painel e propostas também exigem distinção de estado.

**Fonte:** complemento, adendo da ER e código.

**Ação proposta:** manter o backlog datado com um espaço de identificação histórica e uma tabela de equivalência; definir uma identificação vigente única para cada objetivo, após inventário. Não basta trocar hífens/zeros nem atribuir silenciosamente o significado mais recente a todos os trechos.

### AUD-04 — Diagramas do volume não representam todo o sistema publicado — prioridade alta

**Documento/seção:** Desenvolvimento, 4.1/4.3/4.4; Monografia, figuras de UC/classes/relacional; PDFs 10–12.

**Trecho/elemento atual:** três atores, UC01–UC14 e seis entidades originais. As notas explicam o recorte, portanto os desenhos podem permanecer como históricos.

**Fonte:** inspeção visual das figuras; código com 13 models SIRE concretos e User; UC15–20/25–30 e Administrador.

**Ação proposta:** preservar e rotular as figuras originais como baseline; acrescentar uma representação da versão 720dc3e com quatro atores e os UC publicados, um modelo de classes atual e um modelo relacional atual. Reservas recentes deve respeitar a decisão de identificação; recuperação e conta precisam ser especificadas antes de ganharem identificadores definitivos. Não incluir UC21–24 candidatos ou tabelas de pagamento como se estivessem publicados.

### AUD-05 — O Mermaid do banco é atual, mas ainda parcial — prioridade média

**Documento/seção:** docs/BANCO_DE_DADOS.md, “Diagrama (entidades e relacionamentos)”.

**Elementos atuais:** as 14 tabelas relevantes aparecem, porém o desenho torna obrigatória a agência do perfil e o usuário que analisou a agência. Nos models, PerfilUsuario.agencia e Agencia.analisada_por aceitam nulo. As associações User → VendaExterna.registrada_por e User → ComprovacaoViagem.enviada_por também não aparecem.

**Fonte:** campos ForeignKey/OneToOne do commit 720dc3e em inventario-codigo.json.

**Ação proposta:** representar agência 0..1 por perfil, usuário analisador 0..1 por agência e acrescentar as duas relações de autoria. Confrontar todas as cardinalidades com null/blank e regras de domínio. LocalEmbarque é copiado para o ponto pelo formulário; não inventar uma FK que não existe. Uma visão simplificada deve declarar o que omite, sem ser chamada de diagrama completo.

### AUD-06 — Recuperação e gestão da própria conta têm cobertura insuficiente — prioridade alta

**Documento/seção:** Requisitos, 5.1 e 6.1; UC01/UC02 e notas de UC12; registros de autenticação.

**Trecho atual:** “Recuperação por código e troca de senha constituem incrementos complementares”, sem descrição completa dos seus objetivos e exceções nos UC.

**Fonte:** rotas recuperar-acesso, minha-conta/codigo, minha-conta/senha e fluxo condicional por e-mail; formulários e views.

**Redação/ação proposta:** especificar consulta de dados próprios, consulta do código, troca de senha com senha atual e recuperação sem sessão, incluindo resposta genérica, invalidação do código anterior, encerramento de sessões, limites de tentativas e exclusão das contas compartilhadas. Separar o fluxo de e-mail condicionado à configuração. Decidir quais objetivos justificam novos UC; não criar um caso por página auxiliar.

### AUD-07 — Requisitos usam rótulos semanticamente diferentes nas matrizes — prioridade alta

**Documento/seção:** ER 5.2 e docs/RASTREABILIDADE.md, tabela UC06/UC07.

**Trechos atuais:** ER: RF-04 cadastrar, RF-05 editar, RF-06 registrar informações. A matriz histórica relaciona UC06 a RF004–RF005 e UC07 a RF006.

**Fonte:** leitura dos títulos e da tabela; views cadastrar_excursao e editar_excursao.

**Ação proposta:** conferir cada vínculo pelo significado, conservar equivalência histórica e identificar o esquema de nomes adotado por versão. A correção não é uma simples conversão RF004 → RF-04: RF-05 e RF-06 têm funções diferentes nas fontes confrontadas.

### AUD-08 — Verificação descrita somente como plano original — prioridade média

**Documento/seção:** Requisitos, seção 10.

**Trecho atual:** “Não está prevista a construção de uma suíte automatizada de testes, nem a realização de testes de regressão.”

**Fonte:** testes existentes, histórico, adendo de verificação de 07/12 e fluxos CI da revisão técnica.

**Redação proposta:** “Na delimitação original não estava prevista uma suíte automatizada. Incrementos posteriores introduziram verificações automatizadas e de regressão; seus procedimentos, versões, resultados e limites constam dos registros datados. Um resultado local não implica validação no ambiente publicado.” Preservar o planejamento histórico e explicitar a mudança real.

### AUD-09 — Propostas e resultados locais precisam continuar distintos do site — prioridade alta

**Documentos/seções:** adendos de PR85/86, adendo CSV de 07/12, registro técnico e texto vigente da monografia.

**Fonte:** rotas/modelos de 720dc3e, ausência do fluxo SolicitacaoReserva na versão publicada, deploy live e branch de revisão.

**Ação proposta:** preservar a nota de que cancelamento/alteração com análise e pedido pendente são candidatos; não desenhá-los como publicados. Manter pagamentos/adicionais/avaliações como propostas sem cobertura de execução. A correção CSV está implementada/testada em outra versão e ainda precisa de decisão de integração e conferência no Render. Não retroagir evidências ao código live.

### AUD-10 — Registros auxiliares ainda dizem que a monografia não mudou — prioridade média

**Documento/seção:** docs/BANCO_DE_DADOS.md e trechos datados de docs/RASTREABILIDADE.md.

**Trecho atual:** “não alteram a monografia” / “a monografia não foi alterada”, em anotações de dezembro anteriores à revisão.

**Fonte:** publicação documental d9267f4, que já inclui as extensões no corpo e nos apêndices.

**Ação proposta:** preservar essas frases como estado da data original e acrescentar nota atual: “A revisão pós-banca incorporou essas extensões na monografia. Os diagramas originais continuam históricos; a modelagem atual deve ser consultada separadamente até sua incorporação.” Não apagar a sequência real de acontecimentos.

## Encaminhamento na espiral

Esta auditoria integra a avaliação e a retomada da análise de riscos da revisão, sem criar novo número de ciclo ou PFC3.

1. Consolidar o inventário e a versão de referência (realizado nesta auditoria).
2. Resolver identificadores e equivalências; formalizar as especificações que faltam com base no comportamento autorizado e nas fontes reais.
3. Atualizar os modelos atuais, mantendo as figuras históricas.
4. Atualizar matrizes, remissões e cópias dos apêndices; conferir o PDF final e os arquivos públicos.
5. Executar somente as verificações correspondentes às mudanças efetivamente aplicadas. Uma revisão de documentos não requer repetir indiscriminadamente todos os testes.

**Esta entrega é a revisão com achados e propostas.** Não alterou requisitos oficiais, UC, diagramas, código ou banco. Assim, a ausência de uma mudança no histórico anterior não é encoberta por uma especificação retroativa.


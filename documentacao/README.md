# Documentação do SIRE para consulta da banca

Publicação atualizada em 08/12/2026. **Os documentos completos estão nesta pasta e podem ser abertos ou baixados sem acesso ao Drive.**

## Situação desta publicação

**Ensaio final da espiral — 08/12/2026:** seis implementações de um recorte do SIRE foram geradas em contextos separados. Texto corrido e requisitos/casos de uso estruturados tiveram 24/24 cenários atendidos em cada uma das três gerações de cada condição. Não foi observada vantagem entre condições. O protocolo foi publicado antes das respostas; consulte [método, códigos e resultados](comparacao-ia-2026-12-08/RESULTADOS.md). O ensaio está no Apêndice I da monografia, sem alteração do site.

**Desenvolvimento, verificação e avaliação executados:** a monografia recebeu revisão estrutural, nove apêndices e evidências antes e depois das correções. A avaliação acrescentou reprodução por HTTP em uma cópia limpa, conferência bibliográfica parcial, diagramas do processo e da arquitetura e folha de aprovação com a composição informada pela autora. Data de aprovação, ficha catalográfica e conferência bibliográfica e institucional integral continuam pendentes. Consulte a [avaliação e continuidade](avaliacao-etapa4/AVALIACAO_E_CONTINUIDADE.md), a [matriz bibliográfica](avaliacao-etapa4/CONFERENCIA_BIBLIOGRAFICA.md) e o [registro histórico da etapa anterior](REVISAO_ETAPA3.md). Não se declara aprovação da banca ou conformidade ABNT integral.

A baseline ER-SIRE 2.1 é a referência histórica; os documentos incluem adendos posteriores. As notas sobre propostas e PRs não integradas foram preservadas. Leia os adendos finais antes de tratar uma descrição como funcionalidade publicada. A monografia distingue o recorte original das extensões de dezembro; as fontes históricas e propostas não integradas foram preservadas como registros datados.

## Ordem sugerida de leitura

**Consolidação aplicada:** requisitos 3.1, casos UC31–35, matriz atual e 12 vistas das extensões foram incorporados aos documentos oficiais e à monografia. Consulte o [registro das alterações e verificações](consolidacao-2026-12-08/README.md) e a [matriz atual](consolidacao-2026-12-08/MATRIZ_ATUAL.md).

**Auditoria de 08/12/2026:** o confronto com o site no commit live `720dc3e` identificou cobertura documental parcial: requisitos de extensões dispersos, identificadores reutilizados e diagramas históricos sem representação completa da versão atual. Consulte o [relatório com correções propostas](auditoria-site-2026-12-08/RELATORIO.md) e a [matriz das 46 rotas](auditoria-site-2026-12-08/matriz-rotas.md). Essa auditoria não declara nova aprovação funcional nem altera os requisitos oficiais.

| Material completo | Função |
| --- | --- |
| [Monografia em revisão](01-monografia-em-revisao.pdf) | Texto revisado com 212 páginas, incluindo os apêndices A–I; referências e elementos institucionais ainda têm pendências explicitadas na avaliação. |
| [Documentação de desenvolvimento](02-documentacao-desenvolvimento.pdf) | Processo, modelos, verificações, apêndices técnicos e adendos. |
| [Especificação de requisitos](03-requisitos.pdf) | Requisitos, prioridades, escopo original e extensões. |
| [Especificação de casos de uso](04-casos-de-uso.pdf) | Casos completos: atores, condições, fluxos principais, alternativos e exceções; UC01–UC14 e extensões identificadas. |
| [Regras de negócio](05-regras-negocio.pdf) | Condições e restrições do domínio, com adendos e regras candidatas identificadas. |
| [Catálogo e ficha da excursão](06-especificacao-catalogo-ficha.pdf) | Especificação complementar e critérios de verificação. |
| [Registro de implementação e verificação](07-registro-implementacao.pdf) | Versões, resultados históricos, alterações e limites da evidência. |
| [Guia de implementação](08-guia-implementacao.pdf) | Roteiro original, PostgreSQL e notas de evolução; propostas não substituem o código publicado. |
| [Definição da tecnologia](09-definicao-tecnologia.pdf) | Justificativas e decisões históricas de tecnologia. |

## Diagramas em arquivos separados

**Modelagem atual das extensões:** [casos de uso](13-diagramas-casos-de-uso-atual.pdf), [classes](14-diagramas-classes-atual.pdf) e [modelo relacional](15-diagramas-relacional-atual.pdf). Os arquivos editáveis, o gerador e os limites estão na [consolidação](consolidacao-2026-12-08/README.md).

**Diagramas históricos da baseline:**

São extrações das páginas da documentação publicada acima, sem redesenho ou atualização de escopo. Os desenhos representam a baseline e não todo o esquema ampliado de dezembro.

- [Casos de uso](10-diagrama-casos-de-uso.pdf): página 42 do PDF de desenvolvimento.
- [Classes](11-diagrama-classes.pdf): página 44.
- [Modelo relacional](12-modelo-relacional.pdf): página 45.

Os diagramas completos e seus comentários continuam disponíveis no documento de desenvolvimento. A extração serve para facilitar a abertura individual.

## Requisitos, código, teste e evidência

Os registros abaixo preservam suas datas. Para a execução de 07/12, consulte o [protocolo e os resultados](verificacao-2026-12-07/RELATORIO.md), as [decisões](verificacao-2026-12-07/DECISOES.md) e as saídas integrais em antes/depois. A [reprodução em cópia limpa](avaliacao-etapa4/AVALIACAO_E_CONTINUIDADE.md) registra a execução HTTP posterior e a repetição dos nove testes complementares. As contagens históricas continuam vinculadas às respectivas versões.

- [Matriz de rastreabilidade](registros-tecnicos/RASTREABILIDADE.md).
- [Verificação funcional original](registros-tecnicos/VERIFICACAO.md).
- [PostgreSQL e concorrência](registros-tecnicos/POSTGRESQL_E_CONCORRENCIA.md).
- [Histórico de autenticação e recuperação](registros-tecnicos/CICLO_LOGIN_E_RECUPERACAO.md).
- [Rodada de aceite de 18/11](registros-tecnicos/ACEITE_FUNCIONAL_FINAL_20261118.md).
- [Evolução dos filtros de 26/11](registros-tecnicos/EVOLUCAO_FILTROS_DESTINOS_20261126.md).
- [Consulta de reservas de 03/12](registros-tecnicos/EVOLUCAO_RESERVAS_RECENTES_20261203.md).

Alguns registros históricos conservam referências ao Drive. A leitura dos documentos acima não depende desses links. As evidências adicionais presentes no repositório podem ser consultadas na [árvore de evidências do código de referência](https://github.com/mianovichiexcursoes-sketch/sire-prototipo/tree/720dc3e31bbf0db343ed66758dce565bcb1656d8/evidencias). A ausência de uma evidência nessa árvore deve ser tratada como pendência de acesso, não como teste aprovado.

## Código e reprodução

O código inicial examinado está em **720dc3e31bbf0db343ed66758dce565bcb1656d8**. A correção local e suas evidências estão na branch `revisao/desenvolvimento-verificacao-2026-12-07`, commit **5f2a5292a9c870bcca651f6d17924d961832ab12**. Essa correção não foi implantada no Render. A `main` contém uma versão de código diferente; publicar os documentos aqui **não integra nem substitui as branches de implementação**.

- [Código de referência fixado](https://github.com/mianovichiexcursoes-sketch/sire-prototipo/tree/720dc3e31bbf0db343ed66758dce565bcb1656d8).
- [Roteiro local de execução](REPRODUZIR.md).
- [Dependências dessa versão](https://github.com/mianovichiexcursoes-sketch/sire-prototipo/blob/720dc3e31bbf0db343ed66758dce565bcb1656d8/requirements.txt).
- [Scripts existentes](https://github.com/mianovichiexcursoes-sketch/sire-prototipo/tree/720dc3e31bbf0db343ed66758dce565bcb1656d8/scripts).

A demonstração no Render tem ciclo de vida próprio. O commit acima identifica a fonte consultada, não comprova por si só o commit atualmente servido pela hospedagem.

## Proveniência e preservação

[Manifesto de arquivos](manifesto.json): identificação das fontes, datas de alteração informadas e SHA-256 de cada PDF. As cópias iniciais foram exportadas em 07/12/2026; seis documentos oficiais foram atualizados e reexportados em 08/12/2026. O manifesto identifica as fontes de cada arquivo. Não se utilizou o PDF com comentários da banca para substituir a monografia.

A disponibilização no GitHub complementa a entrega. A monografia revisada já reúne os documentos essenciais como apêndices chamados no texto; esta pasta oferece cópias para consulta e não substitui esses apêndices. O depósito institucional será tratado separadamente, se aplicável.

Pareceres internos, comentários da banca, declarações não verificadas, dados operacionais reais, bancos, arquivos .env e credenciais não integram esta publicação.

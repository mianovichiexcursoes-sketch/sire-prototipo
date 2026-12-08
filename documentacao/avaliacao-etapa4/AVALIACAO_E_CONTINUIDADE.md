# Avaliação e planejamento da continuidade

Data de referência: 07/12/2026, America/Sao_Paulo. As saídas brutas usam UTC e, por isso, registram 08/12/2026.

Esta é a quarta etapa da revisão acordada: avaliação do que foi desenvolvido e planejamento das pendências. Não cria uma nova numeração de ciclo nem uma etapa acadêmica PFC3. A conclusão técnica é limitada aos cenários executados; não representa aceite da banca.

## Versões e acesso

| Objeto | Identificação e conferência |
| --- | --- |
| Publicação documental anterior | `dcc03ed3d51b7f5fe0318c633adfedb512ed9903`, preservada no histórico. |
| Código inicial examinado | `720dc3e31bbf0db343ed66758dce565bcb1656d8`. |
| Código corrigido e reproduzido | `5f2a5292a9c870bcca651f6d17924d961832ab12`, branch `revisao/desenvolvimento-verificacao-2026-12-07`. |
| Árvore Git conferida | `978b5b4327a5a923d8ca403f2d851c21e7060a73`. |
| Acesso Git sem autenticação | A consulta `ls-remote`, sem credenciais e sem configuração global, retornou a referência da main. Saída em [acesso-git-sem-login.log](acesso-git-sem-login.log). Isso não representa teste de abertura de cada PDF por outro leitor. |
| Integração contínua | [Testes, execução 47964276421](https://github.com/mianovichiexcursoes-sketch/sire-prototipo/actions/runs/47964276421) e [Tutorial no navegador, execução 47964276391](https://github.com/mianovichiexcursoes-sketch/sire-prototipo/actions/runs/47964276391): concluídas com sucesso para o código corrigido. Os nove testes complementares foram conferidos separadamente; não se presume sua inclusão nesses fluxos. |
| Demonstração | A versão servida pelo Render não foi confirmada nesta etapa. A correção não foi implantada por esta revisão. Publicar PDFs na main não integra a branch de implementação. |

## O que a avaliação acrescentou

| Documento e seção | Problema ou decisão | Alteração e conferência |
| --- | --- | --- |
| Monografia, 2.10 e Quadro 1 | Algumas comparações ainda descreviam a ausência de assentos como estado atual de todo o projeto. | Delimitação explícita ao recorte original ER-SIRE 2.1; extensões posteriores permanecem separadas. Fonte: requisitos, casos de uso e histórico técnico. |
| Monografia, 3.1 e referências | A referência Dias (2021) não era sustentada pelo arquivo localizado. | Leitura dos nove diapositivos originais; classificação relacionada às páginas 2, 6 e 8. Ano provável `[2025?]`, com incerteza e origem do dado registradas na [conferência bibliográfica](CONFERENCIA_BIBLIOGRAFICA.md). |
| Monografia, 3.2 e 3.4.1 | Necessidade de representar o processo e os componentes. | Duas novas figuras, com chamadas, títulos e fontes. Desenhos baseados no método descrito e no código; fontes editáveis DOT incluídas nesta pasta. Imagens anteriores preservadas e figuras do corpo renumeradas. |
| Monografia, 3.2.1 e 3.3 | Remissão antiga a documentos externos e generalização do esquema de dados. | Remissões aos apêndices e distinção entre migração inicial e ampliações posteriores. |
| Monografia, 4.1 | Vocabulário pouco direto. | Título alterado para “Documentação de Engenharia de Software”, mantendo o conteúdo e o encadeamento com os objetivos. |
| Monografia, Apêndices D e F.7; registro técnico, seção 16 | A etapa anterior ainda não continha a reprodução funcional em cópia nova. | Registro do ambiente limpo, roteiro HTTP, resultado, falha preliminar do instrumento e seus limites. |
| Monografia, Apêndice G | O levantamento contextual estava fora do volume e seu alcance precisava ser delimitado. | Síntese das 14 perguntas, relação com o recorte e limites da fonte. O arquivo não identifica participante nem data; esses dados não foram inventados. A síntese atual não é apresentada como decisão histórica de requisitos. |
| Monografia, elementos iniciais | Faltava preparar a composição da folha de aprovação. | Nomes dos três titulares e do suplente informados pela autora. Data e ficha catalográfica ficam para conferência com o professor, conforme solicitado; nenhuma assinatura ou aprovação foi simulada. |
| Monografia, sumário, lista de ilustrações e PDF | As inserções alteraram a paginação. | Exportação e confronto dos títulos e páginas; PDF com 180 páginas e sete apêndices, com figuras anteriores preservadas e duas novas figuras. Conferência visual da folha de aprovação, novas figuras, listas e aberturas. Não houve páginas vazias nem texto fora dos limites laterais examinados. Isso não substitui revisão institucional integral. |

As substituições textuais desta etapa estão em [AJUSTES_TEXTUAIS.json](AJUSTES_TEXTUAIS.json). Esse registro descreve alterações reais, sem reconstruir uma conversa histórica de IA ausente.

## Reprodução em cópia limpa

Foram usados um novo checkout do código corrigido, uma venv nova e as dependências de `requirements.txt`. O roteiro [reproduzir_http.py](reproduzir_http.py) criou um banco SQLite descartável e credenciais aleatórias, que não foram gravadas nas evidências. Não reutilizou o banco público.

| Conferência | Resultado | Evidência |
| --- | --- | --- |
| Instalação e preparação | Dependências instaladas; check, migrate e criar_demo concluídos. | [instalacao.log](instalacao.log) e arquivos em [http](http). |
| Fluxo por HTTP real | 14 requisições de aplicação, com sessões e CSRF: autenticação, cadastro de excursão, embarque, publicação, reserva, consultas e CSV. Códigos de resposta esperados conferidos. | [resultado-http.json](http/resultado-http.json) e [servidor-local.log](http/servidor-local.log). |
| Estado final | Uma reserva de três vagas; duas disponíveis; login em maiúsculas aceito. | Campo conferencias do resultado. |
| Exportação | Nome fictício iniciado por fórmula recebeu prefixo textual no CSV; texto original permaneceu no banco. | Resultado HTTP; proteção delimitada, sem promessa de comportamento universal em planilhas. |
| Testes complementares | Nove aprovações na cópia limpa com SQLite. | [seguranca-copia-limpa.log](seguranca-copia-limpa.log). |
| Instrumento preliminar | As requisições terminaram, mas o resumo falhou por consultar um atributo inexistente. Corrigida a coleta para `calcular_disponibilidade()`, sem alteração da aplicação; execução completa repetida. | [http-preliminar](http-preliminar), incluindo o roteiro usado na primeira execução. |

Os totais da suíte PostgreSQL e SQLite da etapa anterior continuam em [verificacao-2026-12-07](../verificacao-2026-12-07/RELATORIO.md). Não foram recontados como novas execuções desta etapa. A reprodução atual não repete concorrência PostgreSQL, não testa SMTP ou armazenamento externo real e não constitui avaliação de usabilidade ou reprodução por um segundo leitor.

## Avaliação dos encaminhamentos

A matriz interna mantém a origem de cada orientação: documento anotado, documento recebido ou orientação relatada pela autora. Não se atribui ao professor uma interpretação de marcação sem explicação. Os pareceres privados não são republicados neste pacote.

| Controle | Situação observada | Próxima conferência |
| --- | --- | --- |
| REV-01 — Propósito e contribuição | Desenvolvimento do SIRE e análise documental do processo assistido por IA explicitados. | Aceite acadêmico e leitura por outra pessoa. |
| REV-02 — Introdução | Encadeamento revisto na etapa anterior e conferido nesta avaliação. | Compreensão por outro leitor. |
| REV-03 — Problema e objetivos | Relacionados ao procedimento e às evidências disponíveis. | Conferência do orientador, sem alegar causalidade sobre qualidade de prompts. |
| REV-04 — Uso de IA | Tarefas assistidas e limites descritos. | Preencher apenas lacunas históricas que tenham fonte real. |
| REV-05 — Declaração e normas | Não se copiou o modelo com versão indefinida ou revisão integral não comprovada. | Confirmar íntegra e pertinência das normas institucionais. |
| REV-06 — Rastreabilidade | Episódio CSV relaciona risco, critério, código, falha, correção e repetição. | Ampliar episódios históricos somente quando houver registros suficientes. |
| REV-07 — Reprodução | Ambiente novo e fluxo HTTP executados. | Reprodução por outro leitor e navegador gráfico. |
| REV-08 — Apêndices | A–G no próprio volume. | Completar identificação do levantamento se existir fonte legítima. |
| REV-09 — Acesso | Pacote público e histórico preservado. | Abertura dos materiais por outro leitor; depósito institucional separado, se exigido. |
| REV-10 — Referências | Conferência parcial, com correções sustentadas e lacunas explícitas. | Obter edições e textos ainda indisponíveis e conferir cada paráfrase. |
| REV-11 — Clareza | Termos explicados e comparações de escopo qualificadas. | Revisão de compreensão por outro leitor. |
| REV-12 — Figuras | Fluxograma e arquitetura incluídos e conferidos. | Aceite acadêmico da representação. |
| REV-13 — Marcações ambíguas | Trechos localizados; fonte Dias e lacunas da entrevista verificadas. | A intenção exata de comentário ambíguo não foi presumida. |
| REV-14 — Normalização | Lista, sumário, figuras e páginas conferidos no PDF. | Ficha catalográfica, data oficial, fontes e exigências atuais do IFSP; conformidade integral ainda não declarada. |
| REV-15 — Segurança | Cenários locais delimitados executados; CSV corrigido e repetido. | Ampliar cobertura conforme risco, sem classificar o sistema como seguro em geral. |

## Continuidade, em ordem de dependência

1. Concluir a conferência das edições, dos textos e das paráfrases ainda pendentes na matriz bibliográfica; ajustar apenas o que tiver sustentação.
2. Obter do professor e da biblioteca os elementos institucionais pendentes. A autora informou que tratará data e ficha posteriormente.
3. Pedir a outro leitor que siga o roteiro e avalie clareza, acesso aos materiais e compreensão da contribuição. Ainda não há esse resultado.
4. Decidir a integração do código corrigido, conferir a configuração de publicação e então validar a versão implantada. Essa decisão não foi simulada nesta publicação.
5. Planejar os riscos ainda não cobertos: execução em navegador para XSS, persistência externa real e concorrência entre reserva e venda externa, quando aplicáveis ao incremento. Cada execução futura precisa de escopo, critério e evidência próprios.

Não houve novo requisito de domínio nesta avaliação. Correções editoriais, ampliação de evidência e decisão de implantação permanecem distintas. A monografia continua identificada como **em revisão**, com resultados técnicos reais e pendências acadêmicas explícitas.


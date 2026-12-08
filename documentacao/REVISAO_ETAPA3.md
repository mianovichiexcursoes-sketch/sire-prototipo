# Desenvolvimento e verificação após a devolutiva relatada pela autora

**Registro histórico da etapa 3.** A paginação e as pendências abaixo descrevem o fechamento dessa etapa. A [avaliação posterior](avaliacao-etapa4/AVALIACAO_E_CONTINUIDADE.md) registra o novo PDF com 180 páginas, o Apêndice G, a localização do material original de Dias e a reprodução HTTP em cópia limpa. A data Dias (2021) mencionada abaixo foi corrigida com incerteza explícita; consulte a [conferência bibliográfica atual](avaliacao-etapa4/CONFERENCIA_BIBLIOGRAFICA.md).

## O que foi alterado

| Documento e seção | Alteração | Conferência e limite |
| --- | --- | --- |
| Monografia: resumo e capítulo 1 | Propósito, problema, questões, justificativa e objetivos conectados ao desenvolvimento assistido por IA, orientado por especificação e evidência. | Confronto com os artefatos oficiais; não se criou comparação experimental de ferramentas. |
| Monografia: 3.5 | Procedimento de análise documental de episódios e execução de verificações reproduzíveis. | Identificação de código, ambiente e comandos no Apêndice F. Não recompõe prompts históricos ausentes. |
| Monografia: 4.1–4.4 e conclusão | Distinção entre baseline de outubro, extensões e rodada atual; apresentação das falhas, das correções e da repetição. | Relatórios antes/depois e código da revisão 5f2a5292a9c870bcca651f6d17924d961832ab12. Não implantado na demo. |
| Monografia: Apêndices A–F | Conteúdo textual integral das fontes selecionadas de requisitos, UC, regras, registro e catálogo, acrescido do novo protocolo. Capas redundantes e linhas vazias foram adaptadas. | As fontes selecionadas não tinham imagens ou tabelas; as seis imagens do corpo foram preservadas. Histórico e propostas continuam identificados. |
| Monografia: sumário e lista de ilustrações | Atualização de títulos e paginação por confronto com exportação PDF; retirada de página vazia. | PDF atual com 172 páginas; apêndices nas páginas impressas 56, 85, 118, 124, 157, 168. |
| Monografia: citações e referências | Retirada de autocitações aos documentos do projeto, remissão aos apêndices, remoção de quatro referências sem chamada localizada, correção da ordem dos títulos Django e do escopo da citação arquitetural. | Auditoria completa das paráfrases, edições e exigências institucionais ainda pendente. Não se declara conformidade ABNT integral. |
| Requisitos, casos de uso, desenvolvimento e registro técnico | Adendos datados com critério, versão, execução e estado de publicação. | CR-SEG-CSV-01 refina a exportação do UC26; não renumera a ER-SIRE 2.1. |

As substituições textuais registradas estão em [ALTERACOES_TEXTUAIS.json](verificacao-2026-12-07/ALTERACOES_TEXTUAIS.json). O arquivo não pretende ser uma transcrição integral de chamadas de ferramentas nem da interação histórica de IA.

## Verificação técnica

No PostgreSQL 18.6, passaram os 198 testes da suíte existente e os nove testes complementares. No SQLite, passaram 194 testes, quatro foram ignorados por exigirem PostgreSQL e os nove complementares passaram. Foram preservadas as falhas iniciais. Os testes de foto isolados são subconjunto da suíte; não somá-los ao total.

O exportador CSV foi corrigido. O teste do portfólio teve a fixture corrigida para distinguir itens comuns de itens explicitamente ajustáveis; o carregador não foi alterado. O episódio apresenta risco, critério, código e resultados verificáveis, sem afirmar que a IA foi superior a outro método.

## Limites e próxima avaliação

- A correção está na branch `revisao/desenvolvimento-verificacao-2026-12-07`, commit `5f2a5292a9c870bcca651f6d17924d961832ab12`; não foi integrada à branch da demonstração.
- Não houve auditoria abrangente, ataque no Render, teste SMTP real, planilha aberta para executar fórmulas ou disputa simultânea entre venda externa e reserva online.
- A biblioteca institucional consultada é o manual IFSP Sertãozinho de 2021. Conferir exigências atuais antes do depósito final.
- Foram consultadas as fontes primárias de OWASP, Django, PostgreSQL, IJRASET e o catálogo ICMC-USP. Aberturas dos artigos bit-Tech e IEEE não completaram; o material Dias (2021), as edições dos livros e todas as paráfrases ainda precisam de conferência específica.
- Um segundo leitor ainda não reproduziu o procedimento. A reprodução de verificações não equivale a obter respostas idênticas de IA.

Os documentos atuais são disponibilizados como revisão rastreável, não como trabalho integralmente homologado pela banca.

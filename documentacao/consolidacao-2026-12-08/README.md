# Consolidação da especificação e da modelagem — 08/12/2026

Esta publicação alinha os documentos oficiais às extensões do SIRE examinadas no commit `720dc3e31bbf0db343ed66758dce565bcb1656d8`, servido pelo Render na consulta de 08/12/2026. Não modifica o site nem representa nova execução dos testes funcionais.

## Alterações aplicadas

| Documento | Local e alteração |
| --- | --- |
| Requisitos | Versão 3.1, seção 14: EVO-RF-04–11, EVO-RES-RF-01 e AC-RF-01–05 com critérios e limites. A ER-SIRE 2.1 permanece como referência original. |
| Casos de uso | UC31–35 para conta e recuperação; UC20 permanece Favoritar, e reservas recentes integra UC13; UC16 é extensão condicional da reserva quando existe mapa. |
| Catálogo | Seção 10: correspondência dos identificadores históricos e vigentes; pagamentos continuam proposta não integrada. |
| Desenvolvimento | Apêndice B com a especificação consolidada e 12 vistas atuais; figuras 30–41; 129 páginas. |
| Monografia | Apêndices A, B, D e E alinhados às fontes; novo apêndice H com 12 vistas atuais, figuras 8–19; sumário e lista de ilustrações conferidos; 202 páginas. |
| Registro técnico | Seção 17 com fontes, versão e limites desta consolidação. |

Favoritos, assentos, vendas externas, viajantes/CPF, listas e comprovações, verificação de agências, fotos e cadastros auxiliares estão relacionados na [matriz atual](MATRIZ_ATUAL.md). A recuperação por e-mail permanece condicional: não há comprovação de entrega externa nesta revisão.

## Modelagem e reprodução

O [gerador](gerar_diagramas.py) extrai a estrutura do código fixado usando `git show`; requer Python e Graphviz. Execute-o na raiz do repositório. As fontes DOT, os PDFs e os PNGs estão em [diagramas](diagramas/indice.json). Há quatro vistas de casos de uso, quatro de classes e quatro relacionais. As vistas estruturais cobrem 14 entidades relevantes e as 23 relações declaradas; User é simplificado e classes do framework não são reproduzidas integralmente. Consulte também o [modelo relacional textual](BANCO_DE_DADOS_ATUAL.md).

## Verificação e limites

Foram conferidos os textos exportados dos seis documentos alterados, as referências aos novos requisitos e casos de uso, a cobertura estrutural dos diagramas e a correspondência dos títulos e páginas do sumário. Os PDFs finais da monografia e do desenvolvimento não apresentam páginas vazias nem blocos de texto fora dos limites da página. As imagens foram inspecionadas visualmente por amostragem e em conjunto; isso não substitui revisão institucional integral.

A auditoria anterior permanece como registro datado. Esta consolidação registra a situação documental atual, sem presumir que todos os incrementos passaram pela mesma ordem de atividades. Na espiral, os artefatos sustentam a verificação e a avaliação da evolução: objetivo, riscos, decisões, implementação, evidência e planejamento devem continuar ligados a versões reais. Nenhum número de ciclo ou aceite do professor foi acrescentado.

A correção de código `5f2a529` e seus testes de 07/12 continuam em branch separada e não foram implantados por esta publicação. Conferência bibliográfica e institucional integral, data da aprovação e ficha catalográfica permanecem pendentes. As cópias anteriores dos documentos foram preservadas no Histórico de versões; no Git, as publicações anteriores permanecem nos commits precedentes.

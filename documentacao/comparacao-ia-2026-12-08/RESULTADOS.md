# Resultados do ensaio CMP-IA-01

Ensaio executado em 08/12/2026 por agentes do Work em seis sessões sem herdar o histórico do chat. O protocolo, as duas solicitações e o avaliador foram publicados antes das gerações no commit ccf6f48411b704b091ba135be5a8b121e419efa2. O ensaio não modifica o SIRE nem sua demonstração online.

| Unidade | Condição | Cenários atendidos | Cenários com falha |
| --- | --- | --- | --- |
| E01 | Texto corrido | 24/24 | 0 |
| E02 | Requisitos e casos de uso | 24/24 | 0 |
| E03 | Texto corrido | 24/24 | 0 |
| E04 | Requisitos e casos de uso | 24/24 | 0 |
| E05 | Texto corrido | 24/24 | 0 |
| E06 | Requisitos e casos de uso | 24/24 | 0 |

Em cada condição, as três implementações atenderam aos 24 cenários: média, mínimo e máximo de 24/24; três soluções completas em três; diferença de médias B−A igual a zero. As 144 execuções de cenários são observações internas de seis implementações, não 144 implementações independentes. Não houve falha de infraestrutura ou correção posterior dos códigos. Não se calculou significância estatística.

## Interpretação

A estruturação dos requisitos não apresentou vantagem observável na métrica escolhida. A hipótese de melhora não foi sustentada neste recorte. O teto de desempenho nas duas condições, o número reduzido de gerações e o contrato técnico detalhado limitam a capacidade do ensaio de distinguir efeitos. Não se conclui que requisitos são dispensáveis: as mesmas doze regras estavam presentes nas duas entradas e orientaram o avaliador. O ensaio compara duas representações de informação equivalente, não desenvolvimento com e sem engenharia de software.

O resultado demonstra a reprodução dos comportamentos selecionados em seis implementações independentes quanto ao contexto inicial. Não significa reconstrução do SIRE completo ou código idêntico, nem prova de ausência de falhas fora dos testes. As soluções compartilham esquema e contrato, mas têm arquivos distintos; não se faz inferência sobre diversidade algorítmica. Modelo e configurações não foram alterados deliberadamente entre agentes; identificador exato, temperatura e semente do modelo não foram expostos pela interface. A semente 20261208 serve apenas à ordem de despacho.

## Fontes e reprodução

Fontes normativas: especificação ER-SIRE consolidada 3.1 (baseline original 2.1), RF-16/17/19/20 e UC10/11/12/13. O serviço experimental Python/SQLite omite Django, telas e as extensões posteriores. Os materiais congelados estão em PROTOCOLO.md, CONTRATO.md, solicitacao-informal.md, solicitacao-estruturada.md, equivalencia-informacao.json e avaliar.py. Cada pasta execucoes/E01–E06 contém entrada recebida, código original sem edição, resultados por cenário, saída e erro padrão. As instruções adicionais iguais para os seis agentes constam de instrucoes-gerador.md.

Para repetir a avaliação dos códigos preservados, executar `python documentacao/comparacao-ia-2026-12-08/avaliar.py documentacao/comparacao-ia-2026-12-08/execucoes/E01/solution.py /tmp/E01-resultados.json`, substituindo o identificador. Os bancos são temporários. Para repetir as gerações, abrir novas sessões independentes e usar os mesmos materiais; respostas futuras podem diferir. A reprodução realizada nesta etapa é funcional, não uma reprodução literal das respostas de IA.

O controle de sanidade manual atendeu 24/24; uma mutação que remove o filtro de proprietário foi detectada em T10. Esses dois códigos verificam o avaliador e não compõem a comparação. A identificação e os hashes dos seis artefatos originais constam de resultados.json e sha256.json.

## Avaliação na espiral

Objetivo: investigar o efeito da representação dos requisitos. Riscos: informação desigual, contaminação do contexto e avaliação adaptada às respostas. Decisões: mesmas regras, sessões independentes, critérios congelados e uma tentativa por unidade. Desenvolvimento e verificação: seis gerações e aplicação do mesmo avaliador de 24 cenários. Avaliação: empate e hipótese não sustentada no recorte. Continuidade: avaliação humana independente e, em estudo futuro previamente planejado, tarefa mais complexa com alterações e preservação de comportamentos. O ensaio atual não foi ampliado depois do resultado.

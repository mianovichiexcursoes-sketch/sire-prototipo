# Incremento final da espiral: comparação da apresentação dos requisitos

Data: 08/12/2026. Protocolo registrado antes das gerações. Identificador do estudo: CMP-IA-01, criado para este ensaio, sem renumerar as iterações históricas ou declarar PFC3.

## 1. Objetivos, alternativas e restrições

Pergunta: mantendo as mesmas regras de um recorte do SIRE, a apresentação como requisitos e casos de uso altera a quantidade de cenários atendidos por implementações geradas com IA, em comparação com uma solicitação em texto corrido?

Hipótese de trabalho: a condição estruturada pode facilitar o atendimento das regras. A hipótese pode não ser sustentada. Não se escolhem cenários ou respostas após conhecer os resultados.

O recorte compreende reserva de vaga, seleção de embarque, consulta de reservas próprias e consulta por agência. As fontes são RF-16/17/19/20, RN-05/06/07/08/09/10/12/13 e UC10/11/12/13. A implementação experimental é um serviço Python/SQLite com três funções e sem interface gráfica ou Django. Códigos de resposta e assinaturas são convenções do ensaio, não requisitos novos do produto. Não se reproduz o site completo nem se alteram regras das extensões publicadas. Assentos, CPF, pagamentos, fotos, concorrência e desempenho ficam fora do recorte.

As condições recebem exatamente as mesmas 12 frases normativas. A: frases concatenadas em texto corrido; B: frases identificadas como requisitos e referenciadas em fluxos de casos de uso. Ambas recebem o mesmo contrato técnico, esquema e instrução de gerar uma única solução. Portanto, a condição A também contém requisitos: o ensaio compara representações, não ausência versus presença de toda a engenharia de software. Os textos diferem em comprimento por causa dos títulos e remissões; esse fator não é isolado.

## 2. Análise de riscos e decisões

Vazamento de contexto: seis agentes do Work, cada um sem herdar este chat, sem acesso autorizado ao código do SIRE, às outras respostas e ao avaliador. O isolamento é de contexto e instruções, não uma barreira de segurança do sistema de arquivos. Todos usam o mesmo modelo/configuração herdados da sessão; o nome comercial exato e parâmetros não expostos serão registrados como não disponíveis, sem inventar temperatura ou semente do modelo.

Viés de informação: equivalência das 12 regras publicada separadamente. Viés do avaliador: 24 cenários e códigos esperados fixados antes das respostas; o avaliador não é dado aos geradores. Controle manual de sanidade, não contado como resposta de IA: implementação de referência atende 24/24; mutação que remove o filtro de proprietário falha em T10 (23/24). O teste não é ajustado às respostas recebidas.

Amostra pequena e tarefa simples: três gerações por condição, sem inferência estatística, sem generalização ao SIRE inteiro, a outros modelos ou ao uso comercial. Um teto de 24/24 em ambas será tratado como ausência de diferença observável, não evidência de equivalência universal. Identificadores da tarefa e a extensão do texto podem influenciar a geração. Avaliador e materiais são elaborados com assistência de IA, exigindo revisão humana posterior.

## 3. Desenvolvimento e verificação

Unidade de análise: uma implementação gerada em uma sessão independente. Ordem de despacho embaralhada por random.Random(20261208), registrada em ordem.json. As execuções podem se sobrepor; não se interpreta tempo de resposta como produtividade. Uma resposta por unidade, sem retorno dos resultados ao gerador, sem correção manual ou seleção da melhor resposta. Erros de geração/infraestrutura são preservados e separados de falhas funcionais.

Métrica primária: cenários aprovados / 24 por implementação. Métricas descritivas secundárias: soluções com 24/24, distribuição por condição, falhas por regra e quantidade de correções posteriores (zero por desenho). Não tratar os 72 resultados de uma condição como 72 implementações independentes. Registrar tempos apenas como metadados, sem conclusão de eficiência.

Após receber os seis códigos, executar o mesmo avaliar.py em processos separados com limite de 30 segundos e bancos temporários novos por cenário. Preservar resposta bruta, código extraído sem alteração semântica, identificação da sessão, horários, SHA-256, saídas e erros. Se a resposta vier em bloco Markdown, retirar apenas as cercas e registrar a extração. Não executar os códigos gerados contra dados do SIRE.

## 4. Avaliação e planejamento

Comparar contagens por implementação e explicar os casos divergentes. Relacionar a observação à pergunta, sem afirmar que a hipótese foi comprovada quando houver empate ou evidência insuficiente. Incluir protocolo e resultados como apêndice da monografia, atualizar metodologia, discussão e conclusão para distinguir este ensaio dos registros históricos. A literatura fundamenta a pergunta e a comparação, não substitui os dados do SIRE. A avaliação do orientador e da banca permanece externa ao ensaio.

Critério de encerramento técnico: seis respostas ou falhas de infraestrutura documentadas; mesmo avaliador aplicado sem adaptações; resultados brutos e interpretação publicados; redação atualizada com os limites. Se o ensaio não discriminar as condições, propor tarefa mais complexa ou avaliação independente como trabalho futuro, sem ampliar o experimento após observar o resultado.

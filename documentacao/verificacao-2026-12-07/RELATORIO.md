## F.1 Objetivo, versão e condições

A verificação complementar confronta comportamentos da versão ampliada do SIRE com critérios de autorização, integridade e proteção das saídas. O código inicial é o commit 720dc3e31bbf0db343ed66758dce565bcb1656d8, confirmado no repositório. A revisão é mantida na branch revisao/desenvolvimento-verificacao-2026-12-07. A identificação do commit de correção acompanha o registro técnico. A data civil da execução é 7 de dezembro de 2026, em Brasília; os registros do host usam 8 de dezembro em UTC.

Utilizaram-se Python 3.14.10, Django 6.1.2, psycopg 3.3.9 e Pillow 12.0.0, em Linux. O PostgreSQL 18.6 foi iniciado localmente, com credencial temporária, sem ligação com o banco da demonstração. O mecanismo SQLite utilizou banco de testes em memória. O executor criou e destruiu os bancos de teste. As migrações 0001 a 0013 foram aplicadas. A data do sistema do host era 08/12/2026; essa condição importa para testes que selecionam excursões por data.

## F.2 Procedimento de reprodução

Obter o código da branch de revisão e conferir seu identificador antes da execução. Criar ambiente Python separado e instalar requirements.txt. Para SQLite, manter SIRE_DB_ENGINE=sqlite e indicar SIRE_SQLITE_PATH para um arquivo descartável, sem usar o banco de trabalho da autora. Executar python manage.py test sire --verbosity 2. Para os testes complementares, acrescentar documentacao/verificacao-2026-12-07 ao caminho de módulos do Python e executar python manage.py test test_seguranca_revisao --verbosity 2.

Para PostgreSQL, preparar instância local de teste e uma conta com permissão para criar o banco de teste. Definir SIRE_DB_ENGINE=postgresql, SIRE_DB_NAME, SIRE_DB_USER, SIRE_DB_PASSWORD, SIRE_DB_HOST e SIRE_DB_PORT no ambiente, sem gravar credenciais no repositório. Repetir os dois comandos. O nome do banco de teste deve ser distinto do banco de produção. Guardar a saída integral, o código de retorno, as versões do ambiente e o identificador do código.

Os arquivos de saída são organizados em antes e depois. O primeiro conjunto corresponde ao código inicial e aos oito cenários complementares. O segundo corresponde às correções e a nove cenários, pois foi acrescentada uma verificação de variantes da entrada CSV. O total de métodos de teste não equivale ao número de combinações exercitadas, já que alguns métodos têm subcenários.

## F.3 Critérios e cenários complementares

Os identificadores SEC deste apêndice são rótulos locais do protocolo, não novos requisitos funcionais da baseline. SEC01: um agente de outra agência deve receber HTTP 404 ao consultar a lista de passageiros por identificador; o agente proprietário deve receber HTTP 200. SEC02: um passageiro não deve acessar a lista administrativa nem a análise de agências; esperam-se respostas HTTP 403. Esses cenários relacionam-se à autorização por perfil e agência prevista nos requisitos não funcionais e nas regras RN-03 a RN-05.

SEC03: uma requisição de cadastro de agência sem token CSRF deve receber HTTP 403 e não alterar a contagem de agências. Nesse teste foi ativada explicitamente a fiscalização de CSRF do cliente Django. SEC04: o parâmetro de retorno do login não deve redirecionar a sessão autenticada para domínio externo. SEC05: uma expressão textual de tentativa de injeção no filtro de destino não deve produzir erro, ampliar a listagem ou modificar os registros conferidos.

SEC06: um título persistido contendo marcador de script inofensivo deve aparecer escapado no HTML de detalhes; a resposta não deve conter a marcação executável original. O resultado comprova o tratamento nessa resposta, sem execução em navegador. SEC07: o nome de viajante =1+1 não deve iniciar uma célula exportada como fórmula. SEC07b: variantes com operadores, espaços, tabulação, quebras de linha, caracteres de largura completa, aspas e separador devem continuar em uma única célula textual; um nome comum com acento e ponto e vírgula deve conservar seu conteúdo. O teste do caractere nulo é feito diretamente no normalizador, pois o PostgreSQL não permite armazená-lo em coluna textual.

SEC08: uma página inexistente, com DEBUG desativado para a resposta, deve retornar HTTP 404 sem exibir rastreamento de exceção ou chave secreta. Essa configuração não reproduz, por si, todo o ambiente HTTPS de produção. Os testes SEC01 e SEC02 complementam o controle de acesso; não permitem concluir ausência de falhas em todas as rotas.

## F.4 Resultados antes da correção

Na suíte existente, o SQLite descobriu 198 testes: 193 aprovações, uma falha e quatro ignorados. No PostgreSQL, foram 198 testes: 197 aprovações, uma falha e nenhum ignorado. Em ambos, falhou test_segunda_execucao_nao_duplica_nem_altera: o valor observado foi 419,90, diante da expectativa de 1,00. O teste selecionava um item que podia estar marcado para ajuste pelo carregador, contrariando a regra específica daquele item.

Nos oito testes complementares, ocorreram sete aprovações e uma falha em cada banco. O teste SEC07 encontrou a célula =1+1 sem neutralização. Não foi aberta uma planilha nem executada fórmula. A falha identifica um caminho de exportação que precisava ser tratado; não demonstra que houve exploração no ambiente publicado.

No PostgreSQL, passaram os testes de disputa da última vaga, de dez passageiros por três vagas, de cinco passageiros pela mesma poltrona e de dois envios pela última posição de foto. Os dois cenários de capacidade usam cinco rodadas cada. As requisições são feitas pelo cliente de testes Django, com barreiras entre tarefas; não são um ensaio de carga de rede. Os 17 testes de fotos também foram executados isoladamente e passaram; eles são subconjunto da suíte e não devem ser somados como evidências independentes.

## F.5 Decisão, alteração e nova verificação

A mudança local CR-SEG-CSV-01 refinou a proteção da exportação do UC26, relacionada à proteção de dados RNF-03, sem renumerar a ER-SIRE 2.1. Foram consideradas a retirada de caracteres, a eliminação do CSV e a neutralização na saída. Selecionou-se a neutralização para preservar a funcionalidade e os valores armazenados. O exportador passou a prefixar com apóstrofo as entradas textuais de risco, mantendo o tratamento de aspas e delimitadores do módulo CSV. O tratamento considera espaços e variantes de largura completa.

A OWASP Foundation (s.d.) descreve o risco de fórmulas em exportações e ressalva que estratégias de escape não oferecem garantia universal entre aplicativos, sobretudo após salvar e reabrir o arquivo. Portanto, o critério desta revisão limita-se à exportação original examinada. Não se afirma compatibilidade comprovada com todas as planilhas.

A mudança CR-TEST-PORT-01 corrigiu a preparação do teste do portfólio: utilizou um item sem marcação de ajuste e datas futuras relativas à execução. A regra do carregador não foi modificada. Os testes específicos de ajuste e de preservação de excursões com reservas permaneceram ativos.

Após as alterações, a suíte existente apresentou 198 aprovações e nenhum teste ignorado no PostgreSQL. No SQLite, apresentou 194 aprovações e quatro ignorados, totalizando os mesmos 198 testes descobertos. Os nove testes complementares apresentaram nove aprovações em cada banco. Os quatro testes dependentes de PostgreSQL não são considerados aprovados no SQLite. A correção foi verificada localmente; não foi implantada na demonstração nesta rodada.

## F.6 Evidências, participação de IA e limites

O pacote versionado contém o protocolo DECISOES.md, o roteiro test_seguranca_revisao.py, as saídas integrais antes e depois, o resumo de resultados e os resumos criptográficos dos arquivos. O código anterior, o código alterado e o conjunto de arquivos são identificados pelo Git. As saídas preservam as falhas iniciais em vez de serem substituídas por relatórios de sucesso.

A execução desta revisão foi assistida por IA: leitura dos artefatos, proposição dos cenários, execução automatizada, análise das falhas, alterações e repetição dos testes. Esse registro descreve o trabalho realizado, sem reconstruir solicitações históricas ausentes e sem afirmar que a especificação provocou melhor desempenho da IA em comparação experimental.

Os ensaios utilizaram dados sintéticos e bancos descartáveis. A integração externa de fotos foi simulada nos testes, e parte da suíte utiliza um algoritmo de senha rápido para reduzir o tempo de execução. Não foram realizados ataques na demonstração pública, negação de serviço, teste de resistência de senhas, auditoria abrangente, ensaio SMTP real ou disputa simultânea entre venda externa e reserva online. Esses limites permanecem no planejamento seguinte.


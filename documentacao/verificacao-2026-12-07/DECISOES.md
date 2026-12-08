# Desenvolvimento e verificação — revisão de 7 de dezembro de 2026

Data civil da autora: America/Sao_Paulo. Execução no host em 08/12/2026 UTC.
Código de partida: 720dc3e31bbf0db343ed66758dce565bcb1656d8.
Esta revisão não recebe número inventado de ciclo ou de PFC. Corresponde ao desenvolvimento e à verificação do plano de revisão após a devolutiva relatada pela autora.

## Critérios registrados antes da correção

CR-SEG-CSV-01 é identificador local de mudança, não um novo RF oficial. Refina a proteção da exportação do UC26 e relaciona-se à proteção de dados RNF-03; não implica alterar a baseline ER-SIRE 2.1. Entrada textual de viajante que comece por indicador de fórmula não deve chegar ao CSV como fórmula ativa. Strings iniciadas por =, +, -, @, tabulação ou quebra de linha serão prefixadas com apóstrofo; espaços iniciais serão considerados na identificação. A informação no banco não será alterada. Campos normais, delimitadores e acentos devem ser preservados. Verificar por análise das células exportadas, inclusive pelo endpoint autenticado. Nenhuma planilha será aberta: o resultado não constitui certificação de todos os aplicativos de planilha.

Alternativas: remover caracteres (rejeitada por perda de informação), eliminar CSV (rejeitada por retirar função existente) e prefixar a célula textual no exportador (selecionada por preservar dados armazenados). Não modificar fórmulas de capacidade ou regras de aprovação de agências.

CR-TEST-PORT-01 é correção do teste: distinguir itens comuns de itens explicitamente marcados `ajustar`, cujo comportamento já é atualizar dados sem reservas. O teste geral de não alteração deve empregar um item sem `ajustar` e datas relativas futuras. Preservar os testes específicos que verificam ajuste e proibição de ajuste quando existe reserva. Não alterar o carregador para satisfazer uma asserção que contradiz sua regra explícita.

## Execução inicial e limites

SQLite: 198 testes descobertos, 193 aprovações, uma falha, quatro ignorados. PostgreSQL 18.6: 198 descobertos, 197 aprovações, uma falha, nenhum ignorado. Segurança complementar: oito testes, sete aprovações e uma falha, em cada banco. Fotos: 17 testes aprovados no PostgreSQL; são subconjunto da suíte, não resultados adicionais independentes.

A falha de CSV preservou a string inofensiva `=1+1` como início de célula. Não se abriu Excel/LibreOffice nem se executou fórmula. A falha de portfólio retornou 419,90 onde o teste esperava 1,00; o item selecionado estava sujeito à regra explícita de ajuste.

Dados sintéticos, bancos de teste descartáveis, execução local pelo cliente de testes Django. `DEBUG=False` nos oito testes complementares não reproduz toda a configuração HTTPS de produção. CSRF foi imposto explicitamente no teste SEC03; os demais cenários não devem ser descritos como requisições de navegador real. A suíte existente usa hash rápido em parte dos testes; não mede resistência de senha. A comunicação externa de fotos é simulada na regressão. Não foram realizados ataques no Render, negação de serviço, auditoria abrangente, verificação SMTP real ou ensaio reserva versus venda externa simultâneas.

## Rastreabilidade documental

Apêndice A: requisitos e notas de versão. B: casos de uso. C: regras de negócio. D: registro técnico histórico. E: especificação de catálogo. F: protocolo e resultados desta revisão. Registros históricos são preservados; a rodada atual é identificada separadamente. Não reconstruir prompts de IA inexistentes nem inferir vantagem causal da ferramenta a partir de testes aprovados.

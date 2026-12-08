# Matriz consolidada de requisitos, casos de uso e verificação

Referência funcional: 720dc3e31bbf0db343ed66758dce565bcb1656d8. Consolidação documental de 08/12/2026. A matriz relaciona os procedimentos e arquivos existentes; não representa nova execução nem altera datas das evidências. Os testes Django do SIRE estão em sire/tests, salvo indicação.

| Objetivo | Requisito vigente | Implementação | Procedimento localizado |
| --- | --- | --- | --- |
| UC01 | RF-01/03; RNF-03 | cadastro_passageiro | test_conta.py |
| UC02 | RF-02/03 | LoginSireForm; LoginView/LogoutView | test_login.py |
| UC03/04 | RF-12/13/14; CAT-RF-01/05/06 | catalogo; buscar_excursoes; FiltroCatalogoForm | test_filtros_destinos.py |
| UC05 | RF-15/23; CAT-RF-04 | detalhe_excursao | test_cenarios_vf.py |
| UC06 | RF-04/06; CAT-RF-02/05/06 | cadastrar_excursao | test_cenarios_vf.py; test_filtros_destinos.py |
| UC07 | RF-05/06; CAT-RF-02/03/05/06 | editar_excursao; adicionar_foto; remover_foto | test_cenarios_vf.py; test_fotos_regressao.py |
| UC08 | RF-07; EVO-RF-06 | cadastrar_ponto_embarque | test_cadastros_agente.py |
| UC09 | RF-10/11; EVO-RF-11 | publicar_excursao | test_cenarios_vf.py; test_lista_e_aprovacao.py |
| UC10/11 | RF-16/17/23; EVO-RF-08 | realizar_reserva; ReservaForm | test_viajantes_favoritos.py; test_concorrencia.py |
| UC12 | RF-19; EVO-RF-08/10 | minhas_reservas | test_viajantes_favoritos.py; test_lista_e_aprovacao.py |
| UC13 | RF-20; EVO-RES-RF-01 | reservas_excursao; reservas_recentes_agencia | test_reservas_recentes.py |
| UC14 | RF-21; EVO-RF-08/10 | passageiros_excursao | test_viajantes_favoritos.py |
| UC15/16 | EVO-RF-04 | mapa_assentos; ReservaForm; Assento | test_assentos.py |
| UC17 | EVO-RF-05 | modelos_onibus; ModeloOnibus | test_cadastros_agente.py |
| UC18 | EVO-RF-06 | locais_embarque; LocalEmbarque | test_cadastros_agente.py |
| UC19 | EVO-RF-07/08 | vendas_externas; VendaExterna | test_cadastros_agente.py; test_viajantes_favoritos.py |
| UC20 | EVO-RF-09 | favoritos; alternar_favorito; Favorito | test_viajantes_favoritos.py |
| UC25 | EVO-RF-08/10 | dados_viajante | test_lista_e_aprovacao.py |
| UC26 | EVO-RF-10; RNF-03 | lista_oficial_view; lista_oficial_csv | test_lista_e_aprovacao.py; SEC07/SEC07b na revisão 5f2a529 |
| UC27 | EVO-RF-10 | ComprovacaoViagem; lista_oficial_view | test_lista_e_aprovacao.py |
| UC28/29/30 | EVO-RF-11 | cadastro_agencia; verificacao_agencia; adm_agencia | test_lista_e_aprovacao.py |
| UC31 | AC-RF-01 | minha_conta | test_conta.py |
| UC32 | AC-RF-02 | meu_codigo; recuperacao.codigo_de | test_recuperacao.py |
| UC33 | AC-RF-03 | TrocarSenhaView | test_conta.py |
| UC34 | AC-RF-04 | recuperar_por_codigo; RecuperacaoPorCodigoForm | test_recuperacao.py |
| UC35 (condicional) | AC-RF-05 | RecuperarSenhaView e redefinição do Django | test_recuperacao.py; envio externo não comprovado |

UC21–UC24 continuam identificadores de propostas não integradas. UC20 significa Favoritar; últimas reservas é extensão de UC13. No backlog histórico, EVO-RF-05 era proposta de CPF e EVO-RF-06 era pagamento; na especificação vigente, são modelos de ônibus e locais de embarque, enquanto documentos de viajantes integram EVO-RF-08. As referências RF004–RF006 das matrizes originais são preservadas como históricas; a associação vigente por significado é UC06 → RF-04/RF-06 e UC07 → RF-05/RF-06.

A numeração UC31–UC35 identifica objetivos já existentes no código de referência e explicitados na especificação consolidada. Sua atribuição não significa que os testes históricos já usassem essa numeração. A recuperação por e-mail é condicional; existência de rota, teste simulado e e-mail recebido são estados distintos.

Os comentários históricos de LocalEmbarque/PontoEmbarqueForm que usam EVO-RF-05 devem ser lidos como EVO-RF-06 no inventário vigente. Esta consolidação documental não altera arquivos de aplicação ou cria um deploy para corrigir comentários.

Por que o SIRE?, aviso de privacidade, ajuda contextual e mostrar senha são conteúdos/controles transversais, vinculados aos fluxos de consulta, cadastro, acesso e usabilidade. Uma página auxiliar não exige um novo UC. O Admin interno do Django permanece uma superfície técnica separada do UC30.

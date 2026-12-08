# Matriz de rotas do SIRE e cobertura documental

Fonte: sire/urls.py do commit 720dc3e31bbf0db343ed66758dce565bcb1656d8. São 46 padrões de rota; uma rota não equivale necessariamente a um caso de uso. As páginas condicionais e operações de escrita foram confrontadas com código/documentos, sem afirmar nova execução de todas as operações.

| Nome / rota | Requisito localizado | Caso ou fluxo localizado | Avaliação |
| --- | --- | --- | --- |
| catalogo — `/` | RF-12/13/14; CAT-RF-01/05/06 | UC03/04 | Coberto; esclarecer a versão e rastreabilidade |
| cadastro_passageiro — `/cadastro/` | RF-01/03 e RNF-03 | UC01 | Notas de extensão; consolidar novos campos |
| login — `/login/` | RF-02/03 | UC02 | Login coberto; explicitar saída e extensões |
| recuperar_por_codigo — `/recuperar-acesso/` | Incrementos de acesso sem RF completo na ER principal | Notas em UC01/02 | Parcial: formalizar objetivo, fluxo e exceções |
| minha_conta — `/minha-conta/` | Consulta de dados próprios; sem RF explícito consolidado | Notas em UC12 e registro de abas | Parcial; vincular comportamento e critérios |
| meu_codigo — `/minha-conta/codigo/` | Incrementos de acesso sem RF completo na ER principal | Notas em UC01/02 | Parcial: formalizar objetivo, fluxo e exceções |
| trocar_senha — `/minha-conta/senha/` | Incrementos de acesso sem RF completo na ER principal | Notas em UC01/02 | Parcial: formalizar objetivo, fluxo e exceções |
| privacidade — `/privacidade/` | RNF-03; aceite de cadastro | UC01; referência no fluxo de reserva | Transversal; não exige UC por página |
| recuperar_senha — `/recuperar-senha/` | Recuperação condicional por e-mail | Sem fluxo completo atual | Parcial; disponibilidade condicionada à configuração |
| recuperacao_enviada — `/recuperar-senha/enviado/` | Recuperação condicional por e-mail | Sem fluxo completo atual | Parcial; disponibilidade condicionada à configuração |
| redefinir_senha — `/redefinir-senha/<uidb64>/<token>/` | Recuperação condicional por e-mail | Sem fluxo completo atual | Parcial; disponibilidade condicionada à configuração |
| senha_redefinida — `/redefinir-senha/concluida/` | Recuperação condicional por e-mail | Sem fluxo completo atual | Parcial; disponibilidade condicionada à configuração |
| logout — `/logout/` | RF-02/03 | UC02 | Login coberto; explicitar saída e extensões |
| agente_excursoes — `/agente/excursoes/` | RF-04/05/20/21 | Navegação para UC06–09/13/14 | Página agregadora; não exige UC próprio |
| reservas_recentes_agencia — `/agente/reservas/` | EVO-RES-RF-01 | Extensão do UC13; adendo usa UC20 | Conflito de identificação: AUD-02 |
| cadastrar_excursao — `/agente/excursoes/nova/` | RF-04/06; CAT-RF-02/05/06 | UC06 | Coberto; equivalência RF divergente na matriz |
| adicionar_foto — `/agente/excursoes/<int:id>/fotos/nova/` | CAT-RF-03 | UC07 estendido | Coberto em complemento; ausência na modelagem original |
| remover_foto — `/agente/excursoes/<int:id>/fotos/<int:foto_id>/excluir/` | CAT-RF-03 | UC07 estendido | Coberto em complemento; ausência na modelagem original |
| editar_excursao — `/agente/excursoes/<int:id>/editar/` | RF-05/06; CAT-RF-02/05/06 | UC07 | Coberto; equivalência RF divergente na matriz |
| cadastrar_ponto_embarque — `/agente/excursoes/<int:id>/embarques/novo/` | RF-07; EVO-RF-06 | UC08/18 | Coberto; cadastro reutilizável precisa da visão atual |
| publicar_excursao — `/agente/excursoes/<int:id>/publicar/` | RF-10/11; EVO-RF-11 | UC09/30 | Coberto nos casos; consolidar aprovação na ER |
| buscar_excursoes — `/buscar/` | RF-12/13/14; CAT-RF-01/05/06 | UC03/04 | Coberto; esclarecer a versão e rastreabilidade |
| detalhe_excursao — `/excursao/<int:id>/` | RF-15/23; CAT-RF-04/06 | UC05 | Coberto com extensões |
| imagem_excursao — `/fotos/<int:foto_id>/imagem/` | CAT-RF-03/04; RNF-02/03 | UC03/05/07 estendidos | Rota auxiliar; não é UC novo |
| realizar_reserva — `/excursao/<int:id>/reservar/` | RF-16/17/23; EVO-RF-04/08/11 | UC10/11/16 | Parcial na ER; fluxo atual descrito nos casos |
| mapa_assentos — `/agente/excursoes/<int:id>/assentos/` | EVO-RF-04 | UC15 | Adendo resumido; atualizar modelos |
| modelos_onibus — `/agente/onibus/` | EVO-RF-05 vigente | UC17 | ID colide com CPF no backlog: AUD-03 |
| editar_modelo_onibus — `/agente/onibus/<int:modelo_id>/` | EVO-RF-05 vigente | UC17 | ID colide com CPF no backlog: AUD-03 |
| locais_embarque — `/agente/embarques/` | EVO-RF-06 vigente | UC18 | ID colide com pagamento no backlog: AUD-03 |
| excluir_local_embarque — `/agente/embarques/<int:local_id>/excluir/` | EVO-RF-06 vigente | UC18 | ID colide com pagamento no backlog: AUD-03 |
| vendas_externas — `/agente/excursoes/<int:id>/vendas-externas/` | EVO-RF-07 | UC19 | Coberto em adendo; atualizar modelos |
| liberar_venda_externa — `/agente/excursoes/<int:id>/vendas-externas/<int:venda_id>/liberar/` | EVO-RF-07 | UC19 | Coberto em adendo; atualizar modelos |
| minhas_reservas — `/minhas-reservas/` | RF-19; EVO-RF-08/10 | UC12 | Parcial na ER; casos incluem viajantes/abas |
| dados_viajante — `/minhas-reservas/<int:reserva_id>/viajante/` | EVO-RF-08/10 no desenvolvimento | UC25 e notas de UC10/12 | Falta consolidar RF na ER principal |
| favoritos — `/minha-conta/favoritos/` | EVO-RF-09 no desenvolvimento | UC20 Favoritar excursão | Falta RF na ER; colisão UC20 no adendo |
| alternar_favorito — `/excursao/<int:id>/favorito/` | EVO-RF-09 no desenvolvimento | UC20 Favoritar excursão | Falta RF na ER; colisão UC20 no adendo |
| lista_oficial — `/agente/excursoes/<int:id>/lista-oficial/` | EVO-RF-10 no desenvolvimento | UC26/27 | Falta RF na ER; correção CSV separada do live |
| lista_oficial_csv — `/agente/excursoes/<int:id>/lista-oficial.csv` | EVO-RF-10 no desenvolvimento | UC26/27 | Falta RF na ER; correção CSV separada do live |
| baixar_comprovacao — `/agente/excursoes/<int:id>/comprovacao/` | EVO-RF-10 no desenvolvimento | UC26/27 | Falta RF na ER; correção CSV separada do live |
| cadastro_agencia — `/agencias/cadastro/` | EVO-RF-11 no desenvolvimento | UC28 | Falta RF completo na ER principal |
| verificacao_agencia — `/agente/verificacao/` | EVO-RF-11; RNF-02/03 | UC29/30 | Falta RF completo na ER principal |
| baixar_comprovante — `/comprovantes/<int:comprovante_id>/` | EVO-RF-11; RNF-02/03 | UC29/30 | Falta RF completo na ER principal |
| adm_agencias — `/administracao/agencias/` | EVO-RF-11; RNF-01/02/03 | UC30 | Códigos/templates conferidos; sem login Administrador |
| adm_agencia — `/administracao/agencias/<int:agencia_id>/` | EVO-RF-11; RNF-01/02/03 | UC30 | Códigos/templates conferidos; sem login Administrador |
| reservas_excursao — `/agente/excursoes/<int:id>/reservas/` | RF-20 e extensões | UC13 | Coberto; explicitar vendas e dados por viajante |
| passageiros_excursao — `/agente/excursoes/<int:id>/passageiros/` | RF-21 e EVO-RF-08/10 | UC14/26 | Coberto nos casos; consolidar RF e modelo atual |

## Superfície técnica adicional

`/admin/` pertence ao Django, em sire_project/urls.py. Agencia e PerfilUsuario estão registrados em sire/admin.py. Não equivale ao UC30 nem implica administração de todas as entidades. Sua finalidade e seu acesso precisam estar delimitados no manual/arquitetura.

## Diagramas

Os diagramas publicados de UC/classes/relacional representam a baseline e não cobrem todas estas extensões. O Mermaid em docs/BANCO_DE_DADOS.md acrescenta tabelas atuais, mas tem omissões e cardinalidades a corrigir descritas no relatório. O inventário inclui treze models concretos SIRE, exclui ArquivoPrivado abstrato e enumerações, e considera User separadamente.

from django.conf import settings
from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy
from . import views, views_aprovacao
from .forms import LoginSireForm, RecuperacaoSenhaForm

app_name = "sire"
urlpatterns = [
    path("", views.catalogo, name="catalogo"),
    path("cadastro/", views.cadastro_passageiro, name="cadastro_passageiro"),
    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="sire/login.html",
            authentication_form=LoginSireForm,
            # O link de recuperação só aparece com o envio de e-mail configurado.
            extra_context={"recuperacao_ativa": bool(settings.SIRE_RESET_DOMAIN)},
        ),
        name="login",
    ),
    # Recuperação por código (extensão): funciona para toda conta, sem e-mail.
    path("recuperar-acesso/", views.recuperar_por_codigo, name="recuperar_por_codigo"),
    path("minha-conta/", views.minha_conta, name="minha_conta"),
    path("minha-conta/codigo/", views.meu_codigo, name="meu_codigo"),
    path("minha-conta/senha/", views.TrocarSenhaView.as_view(), name="trocar_senha"),
    path("privacidade/", views.privacidade, name="privacidade"),
    path(
        "recuperar-senha/",
        views.RecuperarSenhaView.as_view(
            form_class=RecuperacaoSenhaForm,
            template_name="sire/recuperar_senha.html",
            email_template_name="sire/recuperar_senha_email.txt",
            subject_template_name="sire/recuperar_senha_assunto.txt",
            success_url=reverse_lazy("sire:recuperacao_enviada"),
        ),
        name="recuperar_senha",
    ),
    path(
        "recuperar-senha/enviado/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="sire/recuperacao_enviada.html",
        ),
        name="recuperacao_enviada",
    ),
    path(
        "redefinir-senha/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="sire/redefinir_senha.html",
            success_url=reverse_lazy("sire:senha_redefinida"),
        ),
        name="redefinir_senha",
    ),
    path(
        "redefinir-senha/concluida/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="sire/senha_redefinida.html",
        ),
        name="senha_redefinida",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
]
urlpatterns += [
    path("agente/excursoes/", views.agente_excursoes, name="agente_excursoes"),
    path("agente/reservas/", views.reservas_recentes_agencia, name="reservas_recentes_agencia"),
    path("agente/excursoes/nova/", views.cadastrar_excursao, name="cadastrar_excursao"),
    path("agente/excursoes/<int:id>/fotos/nova/", views.adicionar_foto, name="adicionar_foto"),
    path("agente/excursoes/<int:id>/fotos/<int:foto_id>/excluir/", views.remover_foto, name="remover_foto"),
    path(
        "agente/excursoes/<int:id>/editar/",
        views.editar_excursao,
        name="editar_excursao",
    ),
]
urlpatterns += [
    path(
        "agente/excursoes/<int:id>/embarques/novo/",
        views.cadastrar_ponto_embarque,
        name="cadastrar_ponto_embarque",
    ),
    path(
        "agente/excursoes/<int:id>/publicar/",
        views.publicar_excursao,
        name="publicar_excursao",
    ),
]

urlpatterns += [
    path("buscar/", views.buscar_excursoes, name="buscar_excursoes"),
    path("excursao/<int:id>/", views.detalhe_excursao, name="detalhe_excursao"),
    path("fotos/<int:foto_id>/imagem/", views.imagem_excursao, name="imagem_excursao"),
]
urlpatterns += [
    path("excursao/<int:id>/reservar/", views.realizar_reserva, name="realizar_reserva"),
    path("agente/excursoes/<int:id>/assentos/", views.mapa_assentos, name="mapa_assentos"),
    path("agente/onibus/", views.modelos_onibus, name="modelos_onibus"),
    path("agente/onibus/<int:modelo_id>/", views.modelos_onibus, name="editar_modelo_onibus"),
    path("agente/embarques/", views.locais_embarque, name="locais_embarque"),
    path("agente/embarques/<int:local_id>/excluir/", views.locais_embarque, name="excluir_local_embarque"),
    path("agente/excursoes/<int:id>/vendas-externas/", views.vendas_externas, name="vendas_externas"),
    path("agente/excursoes/<int:id>/vendas-externas/<int:venda_id>/liberar/", views.vendas_externas, name="liberar_venda_externa"),
]
urlpatterns += [
    path("minhas-reservas/", views.minhas_reservas, name="minhas_reservas"),
    path(
        "minhas-reservas/<int:reserva_id>/viajante/", views.dados_viajante, name="dados_viajante"
    ),
    path("minha-conta/favoritos/", views.favoritos, name="favoritos"),
    path("excursao/<int:id>/favorito/", views.alternar_favorito, name="alternar_favorito"),
    # EVO-RF-10: lista ANTT/ARTESP e comprovação da viagem
    path("agente/excursoes/<int:id>/lista-oficial/", views_aprovacao.lista_oficial_view, name="lista_oficial"),
    path("agente/excursoes/<int:id>/lista-oficial.csv", views_aprovacao.lista_oficial_csv, name="lista_oficial_csv"),
    path("agente/excursoes/<int:id>/comprovacao/", views_aprovacao.baixar_comprovacao, name="baixar_comprovacao"),
    # EVO-RF-11: cadastro e aprovação de agências
    path("agencias/cadastro/", views_aprovacao.cadastro_agencia, name="cadastro_agencia"),
    path("agente/verificacao/", views_aprovacao.verificacao_agencia, name="verificacao_agencia"),
    path("comprovantes/<int:comprovante_id>/", views_aprovacao.baixar_comprovante, name="baixar_comprovante"),
    path("administracao/agencias/", views_aprovacao.adm_agencias, name="adm_agencias"),
    path("administracao/agencias/<int:agencia_id>/", views_aprovacao.adm_agencia, name="adm_agencia"),
]
urlpatterns += [
    path(
        "agente/excursoes/<int:id>/reservas/",
        views.reservas_excursao,
        name="reservas_excursao",
    ),
    path(
        "agente/excursoes/<int:id>/passageiros/",
        views.passageiros_excursao,
        name="passageiros_excursao",
    ),
]

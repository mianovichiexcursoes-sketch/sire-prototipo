"""Views do SIRE. Correspondência com os UC em docs/RASTREABILIDADE.md."""

import logging

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import PasswordChangeView, PasswordResetView
from django.core.cache import cache
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, OperationalError, transaction
from django.db.models import Max, Q
from django.http import HttpResponse, HttpResponseRedirect, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from . import recuperacao, drive_fotos
from .destinos import grupos_destinos
from .forms import (
    CadastroPassageiroForm,
    ExcursaoForm,
    FiltroCatalogoForm,
    FotoExcursaoForm,
    EscolherOnibusForm,
    LocalEmbarqueForm,
    ModeloOnibusForm,
    PontoEmbarqueForm,
    RecuperacaoPorCodigoForm,
    ReservaForm,
    VendaExternaForm,
)
from .models import (
    Assento, Excursao, Favorito, FotoExcursao, LocalEmbarque, ModeloOnibus, Reserva, StatusExcursao,
    TipoPerfil, VendaExterna, StatusReserva, SolicitacaoReserva,
)

logger = logging.getLogger("sire.recuperacao")

def cadastro_passageiro(request):
    form = CadastroPassageiroForm((request.POST if request.method == "POST" else None))
    if request.method == "POST" and form.is_valid():
        usuario = form.save()
        # O código é mostrado na própria resposta: não passa pela sessão nem
        # é gravado em lugar algum. Recarregar a página não o exibe de novo.
        return render(
            request,
            "sire/codigo_recuperacao.html",
            {"codigo": recuperacao.codigo_de(usuario), "motivo": "cadastro"},
        )
    return render(request, "sire/cadastro_passageiro.html", {"form": form})


@login_required
def meu_codigo(request):
    """Código atual da conta, para quem já está autenticado."""
    if recuperacao.conta_compartilhada(request.user):
        return render(request, "sire/codigo_recuperacao.html", {"motivo": "compartilhada"})
    return render(
        request,
        "sire/codigo_recuperacao.html",
        {"codigo": recuperacao.codigo_de(request.user), "motivo": "consulta"},
    )


@login_required
def minha_conta(request):
    """Dados da própria conta e atalhos para senha e código de recuperação."""
    return render(
        request,
        "sire/minha_conta.html",
        {
            "perfil": getattr(request.user, "perfil", None),
            "compartilhada": recuperacao.conta_compartilhada(request.user),
        },
    )


class TrocarSenhaView(PasswordChangeView):
    """Troca da própria senha, informando a senha atual."""

    template_name = "sire/trocar_senha.html"
    success_url = reverse_lazy("sire:meu_codigo")

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and recuperacao.conta_compartilhada(request.user):
            raise PermissionDenied("A senha da conta compartilhada não pode ser trocada.")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        resposta = super().form_valid(form)
        messages.success(
            self.request,
            "Senha alterada. O código de recuperação mudou: anote o novo.",
        )
        return resposta


def privacidade(request):
    return render(request, "sire/privacidade.html")


def recuperar_por_codigo(request):
    """Cria uma senha nova com usuário + código de recuperação, sem e-mail."""
    LIMITE, JANELA = 5, 60 * 60
    form = RecuperacaoPorCodigoForm(request.POST if request.method == "POST" else None)
    if request.method == "POST":
        ip = (
            request.META.get("HTTP_X_FORWARDED_FOR", "").split(",")[0].strip()
            or request.META.get("REMOTE_ADDR", "")
        )
        chaves = [
            f"codigo:ip:{ip}",
            f"codigo:usuario:{request.POST.get('username', '').strip().lower()}",
        ]
        if any(cache.get(chave, 0) >= LIMITE for chave in chaves):
            logger.warning("Recuperação por código: limite de tentativas atingido.")
            form.add_error(None, "Muitas tentativas. Aguarde uma hora e tente de novo.")
        elif form.is_valid():
            usuario = form.save()
            for chave in chaves:
                cache.delete(chave)
            logger.info("Recuperação por código: senha redefinida.")
            return render(
                request,
                "sire/codigo_recuperacao.html",
                {"codigo": recuperacao.codigo_de(usuario), "motivo": "redefinicao"},
            )
        else:
            # Só as tentativas que falham contam para o limite.
            for chave in chaves:
                cache.add(chave, 0, JANELA)
                cache.incr(chave)
            logger.info("Recuperação por código: tentativa recusada.")
    return render(
        request,
        "sire/recuperar_por_codigo.html",
        {"form": form, "recuperacao_por_email": bool(settings.SIRE_RESET_DOMAIN)},
    )


class RecuperarSenhaView(PasswordResetView):
    """Recuperação de senha (extensão, fora da baseline) com limite de pedidos.

    No máximo LIMITE pedidos por hora para o mesmo endereço IP e para o mesmo
    e-mail. Acima disso nada é enviado, mas a resposta é a mesma, para não
    revelar se o e-mail existe nem se o limite foi atingido. O contador fica
    na memória do processo: basta para a demonstração de instância única.
    """

    LIMITE = 3
    JANELA = 60 * 60

    def form_valid(self, form):
        ip = (
            self.request.META.get("HTTP_X_FORWARDED_FOR", "").split(",")[0].strip()
            or self.request.META.get("REMOTE_ADDR", "")
        )
        chaves = [
            f"recuperar:ip:{ip}",
            f"recuperar:email:{form.cleaned_data['email'].lower()}",
        ]
        if any(cache.get(chave, 0) >= self.LIMITE for chave in chaves):
            logger.warning("Recuperação de senha: limite de pedidos atingido.")
            return HttpResponseRedirect(self.get_success_url())
        for chave in chaves:
            cache.add(chave, 0, self.JANELA)
            cache.incr(chave)
        # O registro não guarda o e-mail: só quantas contas podem receber o link.
        contas = sum(1 for _ in form.get_users(form.cleaned_data["email"]))
        logger.info("Recuperação de senha: pedido recebido; contas elegíveis: %s.", contas)
        try:
            return super().form_valid(form)
        except Exception:
            # Falha do provedor de e-mail: o motivo fica no registro do servidor
            # e o usuário recebe a mesma resposta neutra, sem página de erro.
            logger.error("Recuperação de senha: o envio falhou; resposta neutra devolvida.")
            return HttpResponseRedirect(self.get_success_url())


def exigir_perfil(request, tipo):
    perfil = getattr(request.user, "perfil", None)
    if (
        not perfil
        or perfil.tipo != tipo
        or (tipo == TipoPerfil.AGENTE and not perfil.agencia_id)
    ):
        raise PermissionDenied("Seu perfil não permite esta operação.")
    return perfil


@login_required
def agente_excursoes(request):
    perfil = exigir_perfil(request, TipoPerfil.AGENTE)
    return render(
        request,
        "sire/agente_excursoes.html",
        {
            "excursoes": Excursao.objects.filter(agencia=perfil.agencia),
            "agencia": perfil.agencia,
        },
    )


@login_required
def cadastrar_excursao(request):
    perfil = exigir_perfil(request, TipoPerfil.AGENTE)
    form = ExcursaoForm((request.POST if request.method == "POST" else None))
    if request.method == "POST" and form.is_valid():
        excursao = form.save(commit=False)
        excursao.agencia = perfil.agencia
        excursao.save()
        messages.success(request, "Excursão cadastrada em RASCUNHO.")
        return redirect("sire:agente_excursoes")
    return render(request, "sire/excursao_form.html", {"form": form})


@login_required
def editar_excursao(request, id):
    perfil = exigir_perfil(request, TipoPerfil.AGENTE)
    # A mesma transação serializa a redução de capacidade e as reservas:
    # no PostgreSQL pelo bloqueio da linha (FOR UPDATE); no SQLite, BEGIN IMMEDIATE.
    with transaction.atomic():
        excursao = get_object_or_404(
            Excursao.objects.select_for_update(), pk=id, agencia=perfil.agencia
        )
        form = ExcursaoForm(
            (request.POST if request.method == "POST" else None), instance=excursao
        )
        if request.method == "POST" and form.is_valid():
            form.save()
            messages.success(request, "Excursão atualizada.")
            return redirect("sire:agente_excursoes")
    return render(
        request, "sire/excursao_form.html",
        {
            "form": form,
            "excursao": excursao,
            "foto_form": FotoExcursaoForm(),
            "drive_pronto": drive_fotos.configurado(),
            "limite_fotos": drive_fotos.LIMITE_FOTOS,
        },
    )



@login_required
@require_POST
def adicionar_foto(request, id):
    perfil = exigir_perfil(request, TipoPerfil.AGENTE)
    # RN-03: negar URL de outra agência antes de validar/processar qualquer arquivo.
    excursao_inicial = get_object_or_404(Excursao, pk=id, agencia=perfil.agencia)
    # Rejeição barata quando já está cheio; a conferência após o lock segue
    # obrigatória para pedidos que cheguem simultaneamente.
    if excursao_inicial.fotos.count() >= drive_fotos.LIMITE_FOTOS:
        messages.error(request, "Limite de seis fotos por excursão.")
        return redirect("sire:editar_excursao", id=id)
    # Arquivo muito acima do limite (ex.: vídeo): recusa pelo tamanho declarado,
    # sem decodificar o conteúdo. A tela já avisa antes do envio (fotos-upload.js).
    try:
        tamanho = int(request.META.get("CONTENT_LENGTH") or 0)
    except ValueError:
        tamanho = 0
    if tamanho > drive_fotos.LIMITE_UPLOAD + 256 * 1024:
        megas = f"{tamanho / (1024 * 1024):.1f}".replace(".", ",")
        messages.error(
            request,
            f"Arquivo grande demais para foto ({megas} MB). Envie somente fotos JPG, "
            "PNG ou WebP de até 5 MB; vídeos não são aceitos.",
        )
        return redirect("sire:editar_excursao", id=id)
    # Valida dados do upload antes de adquirir o bloqueio do registro.
    formulario = FotoExcursaoForm(request.POST, request.FILES)
    if not formulario.is_valid():
        messages.error(request, "Foto inválida: envie um arquivo de imagem JPG, PNG ou WebP de até 5 MB.")
        return redirect("sire:editar_excursao", id=id)
    if not drive_fotos.configurado():
        messages.error(request, "Fotos indisponíveis: falta configurar a conexão com o Google Drive.")
        return redirect("sire:editar_excursao", id=id)
    try:
        jpeg = drive_fotos.preparar_jpeg(formulario.cleaned_data["foto"])
    except ValueError as erro:
        messages.error(request, str(erro))
        return redirect("sire:editar_excursao", id=id)

    # PostgreSQL: bloqueia a linha da excursão ANTES de contar e enviar.
    # Requisições concorrentes à mesma excursão são serializadas até o commit;
    # sem o bloqueio, dois pedidos podem observar 5 fotos e gravar 7.
    with transaction.atomic():
        excursao = get_object_or_404(
            Excursao.objects.select_for_update(), pk=id, agencia=perfil.agencia
        )
        if excursao.fotos.count() >= drive_fotos.LIMITE_FOTOS:
            messages.error(request, "Limite de seis fotos por excursão.")
            return redirect("sire:editar_excursao", id=id)
        try:
            identificador = drive_fotos.enviar(excursao.id, jpeg)
        except drive_fotos.FalhaDrive:
            messages.error(request, "Não foi possível enviar ao Google Drive. Nenhuma foto foi cadastrada.")
            return redirect("sire:editar_excursao", id=id)
        try:
            FotoExcursao.objects.create(excursao=excursao, drive_id=identificador)
        except Exception:
            # Compensação: arquivo remoto não pode ficar órfão após falha do banco.
            try:
                drive_fotos.excluir(identificador)
            except drive_fotos.FalhaDrive:
                logger.error("Upload de foto: não foi possível compensar falha de persistência.")
            raise
    messages.success(request, "Foto enviada ao Google Drive e vinculada à excursão.")
    return redirect("sire:editar_excursao", id=id)

@login_required
@require_POST
def remover_foto(request, id, foto_id):
    perfil = exigir_perfil(request, TipoPerfil.AGENTE)
    excursao = get_object_or_404(Excursao, pk=id, agencia=perfil.agencia)
    foto = get_object_or_404(FotoExcursao, pk=foto_id, excursao=excursao)
    try:
        drive_fotos.excluir(foto.drive_id)
    except drive_fotos.FalhaDrive:
        messages.error(request, "Não foi possível remover do Google Drive; a referência foi preservada.")
        return redirect("sire:editar_excursao", id=id)
    foto.delete()
    from django.core.cache import cache
    cache.delete(f"sire_foto:{foto_id}")
    messages.success(request, "Foto removida da excursão e do Google Drive.")
    return redirect("sire:editar_excursao", id=id)


def imagem_excursao(request, foto_id):
    """Entrega pública só imagens de excursões publicadas; sem link direto ao Drive."""
    foto = get_object_or_404(
        FotoExcursao.objects.select_related("excursao", "excursao__agencia"), pk=foto_id
    )
    publicada = foto.excursao.status == StatusExcursao.PUBLICADA
    perfil = getattr(request.user, "perfil", None) if request.user.is_authenticated else None
    propria = bool(
        perfil
        and perfil.tipo == TipoPerfil.AGENTE
        and perfil.agencia_id == foto.excursao.agencia_id
    )
    if not publicada and not propria:
        raise Http404("Foto não encontrada.")
    if not drive_fotos.configurado():
        raise Http404("Foto temporariamente indisponível.")
    from django.core.cache import cache
    chave = f"sire_foto:{foto.pk}"
    dados = cache.get(chave)
    if dados is None:
        try:
            dados = drive_fotos.baixar(foto.drive_id)
        except drive_fotos.FalhaDrive:
            raise Http404("Foto temporariamente indisponível.")
        cache.set(chave, dados, 3600)
    resposta = HttpResponse(dados, content_type="image/jpeg")
    resposta["X-Content-Type-Options"] = "nosniff"
    # Mesmo após despublicação ou exclusão, não deixar cópias reutilizáveis
    # em navegador, CDN, proxy compartilhado ou cache de página.
    resposta["Cache-Control"] = "private, no-store, no-cache, max-age=0, must-revalidate"
    resposta["Pragma"] = "no-cache"
    resposta["Expires"] = "0"
    return resposta


@login_required
def cadastrar_ponto_embarque(request, id):
    perfil = exigir_perfil(request, TipoPerfil.AGENTE)
    excursao = get_object_or_404(Excursao, pk=id, agencia=perfil.agencia)
    form = PontoEmbarqueForm(
        (request.POST if request.method == "POST" else None), agencia=perfil.agencia
    )
    if request.method == "POST" and form.is_valid():
        ponto = form.save(commit=False)
        ponto.excursao = excursao
        ponto.save()
        digitado = (request.POST.get("local") or "").strip()
        if not form.cleaned_data.get("local_salvo") and form.cleaned_data.get("salvar_no_cadastro"):
            if not perfil.agencia.locais_embarque.filter(nome__iexact=digitado).exists():
                LocalEmbarque.objects.create(agencia=perfil.agencia, nome=digitado[:200])
        messages.success(request, "Ponto de embarque cadastrado.")
        return redirect("sire:agente_excursoes")
    return render(
        request, "sire/ponto_embarque_form.html", {"form": form, "excursao": excursao}
    )


@login_required
@require_POST
def publicar_excursao(request, id):
    perfil = exigir_perfil(request, TipoPerfil.AGENTE)
    with transaction.atomic():
        excursao = get_object_or_404(Excursao, pk=id, agencia=perfil.agencia)
        if excursao.pode_publicar():
            excursao.status = StatusExcursao.PUBLICADA
            excursao.save(update_fields=["status"])
            messages.success(request, "Excursão publicada no catálogo.")
        else:
            messages.error(
                request,
                "Publicação exige RASCUNHO, dados válidos e ao menos um ponto de embarque.",
            )
    return redirect("sire:agente_excursoes")


def catalogo(request):
    excursoes = Excursao.objects.filter(status=StatusExcursao.PUBLICADA).select_related(
        "agencia"
    ).prefetch_related("fotos")
    valor_teto = excursoes.aggregate(teto=Max('valor'))['teto']
    destinos = grupos_destinos(excursoes.order_by().values_list("destino", flat=True).distinct())
    embarques = sorted(set(excursoes.order_by().exclude(
        pontos_embarque__isnull=True
    ).values_list("pontos_embarque__local", flat=True)), key=str.casefold)
    filtros = FiltroCatalogoForm(request.GET or None, destinos=destinos, embarques=embarques)
    if filtros.is_valid():
        dados = filtros.cleaned_data
        criterios = {
            "destino__icontains": dados["destino"],
            "data_saida__gte": dados["saida_de"],
            "data_saida__lte": dados["saida_ate"],
            "tipo_pacote": dados["tipo_pacote"],
            "categoria": dados["categoria"],
        }
        excursoes = excursoes.filter(
            **{campo: valor for campo, valor in criterios.items() if valor}
        )
        if dados["preco_min"] is not None:
            excursoes = excursoes.filter(valor__gte=dados["preco_min"])
        if dados["preco_max"] is not None:
            excursoes = excursoes.filter(valor__lte=dados["preco_max"])
        if dados["destino_catalogo"]:
            excursoes = excursoes.filter(destino__in=destinos[dados["destino_catalogo"]])
        if dados["palavra_chave"]:
            termo = dados["palavra_chave"]
            excursoes = excursoes.filter(
                Q(titulo__icontains=termo) | Q(destino__icontains=termo)
                | Q(descricao__icontains=termo) | Q(roteiro__icontains=termo)
            )
        if dados["embarque"]:
            excursoes = excursoes.filter(pontos_embarque__local=dados["embarque"]).distinct()
        if dados["ordem"] == "preco":
            excursoes = excursoes.order_by("valor", "data_saida", "id")
        elif dados["ordem"] == "preco_desc":
            excursoes = excursoes.order_by("-valor", "data_saida", "id")
    elif filtros.is_bound:
        excursoes = excursoes.none()
    avancados = ("destino", "palavra_chave", "categoria", "embarque",
                 "ordem", "preco_min", "preco_max")
    abrir_avancados = any(request.GET.get(c) or c in filtros.errors for c in avancados)
    return render(request, "sire/catalogo.html", {
        "excursoes": excursoes, "filtros": filtros, "abrir_avancados": abrir_avancados,
        "valor_teto": valor_teto,
    })


def buscar_excursoes(request):
    return catalogo(request)


def detalhe_excursao(request, id):
    excursao = get_object_or_404(Excursao, pk=id, status=StatusExcursao.PUBLICADA)
    return render(request, "sire/detalhe_excursao.html", {"excursao": excursao})


@login_required
def realizar_reserva(request, id):
    exigir_perfil(request, TipoPerfil.PASSAGEIRO)
    excursao = get_object_or_404(Excursao, pk=id, status=StatusExcursao.PUBLICADA)
    if request.method == "GET" and not excursao.possui_vaga():
        messages.error(request, "Não há vagas disponíveis.")
        return render(request, "sire/detalhe_excursao.html", {"excursao": excursao})
    ja_reservou = excursao.reservas_ativas().filter(passageiro=request.user).exists()
    inicial = {}
    if not ja_reservou:
        # Primeira vaga: sugere os dados da própria conta; a pessoa pode trocar.
        perfil = request.user.perfil
        inicial = {
            "nome_viajante": request.user.get_full_name(),
            "nascimento_viajante": perfil.data_nascimento,
        }
    form = ReservaForm(
        (request.POST if request.method == "POST" else None), excursao=excursao,
        initial=inicial,
    )
    if request.method == "POST" and form.is_valid():
        try:
            # O bloqueio é obtido ANTES de reler as vagas. No PostgreSQL,
            # select_for_update() trava a linha da excursão (SELECT ... FOR UPDATE):
            # a segunda reserva espera a primeira confirmar e só então conta as
            # vagas. No SQLite esse recurso é ignorado e quem serializa as
            # gravações é o BEGIN IMMEDIATE configurado em settings.py.
            with transaction.atomic():
                excursao = get_object_or_404(
                    Excursao.objects.select_for_update(),
                    pk=id,
                    status=StatusExcursao.PUBLICADA,
                )
                reserva = Reserva(
                    passageiro=request.user,
                    excursao=excursao,
                    ponto_embarque=form.cleaned_data["ponto_embarque"],
                    assento=form.cleaned_data.get("assento"),
                    nome_viajante=form.cleaned_data["nome_viajante"].strip(),
                    nascimento_viajante=form.cleaned_data["nascimento_viajante"],
                    documento_tipo=form.cleaned_data["documento_tipo"],
                    documento_numero=form.cleaned_data["documento_numero"],
                    telefone_viajante=form.cleaned_data["telefone_viajante"].strip(),
                    status=StatusReserva.PENDENTE,
                )
                reserva.full_clean()
                reserva.save()
            messages.success(request, "Solicitação enviada. Aguarde a aprovação da agência; nenhum pagamento foi realizado.")
            return redirect("sire:minhas_reservas")
        except ValidationError as erro:
            form.add_error(None, "; ".join(erro.messages))
        except IntegrityError:
            # Última barreira: o banco recusa o mesmo assento em duas reservas.
            form.add_error(
                None,
                "Esse assento acabou de ser reservado ou esta pessoa já tem vaga nesta "
                "excursão. Confira e tente de novo.",
            )
        except OperationalError as erro:
            if "locked" not in str(erro).lower() and "busy" not in str(erro).lower():
                raise
            form.add_error(
                None,
                "O banco está ocupado. Tente novamente; a reserva não foi confirmada.",
            )
    return render(
        request,
        "sire/detalhe_excursao.html",
        {
            "excursao": excursao, "form": form, "andares": fileiras_onibus(excursao),
            "ja_reservou": ja_reservou,
        },
    )


def fileiras_onibus(excursao):
    """Andares do ônibus, cada um em fileiras de 4 (2 + corredor + 2)."""
    assentos = list(excursao.assentos.select_related("reserva", "venda_externa"))
    andares = sorted({a.andar for a in assentos})
    resultado = []
    for andar in andares:
        do_andar = [a for a in assentos if a.andar == andar]
        nome = "" if len(andares) == 1 else ("Andar inferior" if andar == 1 else "Andar superior")
        resultado.append(
            {"nome": nome, "fileiras": [do_andar[i:i + 4] for i in range(0, len(do_andar), 4)]}
        )
    return resultado


MODELOS_PADRAO = (
    ("Ônibus 46 lugares", 46, 0),
    ("Ônibus 42 lugares", 42, 0),
    ("Double Deck (DD)", 12, 48),
)


def garantir_modelos_padrao(agencia):
    """Primeiro acesso: deixa prontos os três tipos de ônibus mais comuns (editáveis)."""
    if agencia.modelos_onibus.exists():
        return False
    ModeloOnibus.objects.bulk_create(
        ModeloOnibus(agencia=agencia, nome=n, poltronas_andar_1=a1, poltronas_andar_2=a2)
        for n, a1, a2 in MODELOS_PADRAO
    )
    return True


def criar_assentos(excursao, modelo):
    """Copia o modelo para o pacote: inferior (ou único) primeiro, depois o superior."""
    numeros = [(1, n) for n in range(1, modelo.poltronas_andar_1 + 1)]
    numeros += [
        (2, modelo.poltronas_andar_1 + n) for n in range(1, (modelo.poltronas_andar_2 or 0) + 1)
    ]
    Assento.objects.bulk_create(
        Assento(excursao=excursao, numero=numero, andar=andar) for andar, numero in numeros
    )


@login_required
def modelos_onibus(request, modelo_id=None):
    """EVO-RF-04: cadastro dos tipos de ônibus da agência (46, 42, DD...)."""
    perfil = exigir_perfil(request, TipoPerfil.AGENTE)
    if garantir_modelos_padrao(perfil.agencia):
        messages.info(request, "Deixamos prontos três modelos comuns. Ajuste se precisar.")
    instancia = (
        get_object_or_404(ModeloOnibus, pk=modelo_id, agencia=perfil.agencia) if modelo_id else None
    )
    if request.method == "POST" and request.POST.get("acao") == "excluir" and instancia:
        instancia.delete()
        messages.success(request, "Modelo excluído. Os pacotes que já usavam o mapa não mudam.")
        return redirect("sire:modelos_onibus")
    form = ModeloOnibusForm(
        (request.POST if request.method == "POST" else None),
        instance=instancia, agencia=perfil.agencia,
    )
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Modelo de ônibus salvo.")
        return redirect("sire:modelos_onibus")
    return render(request, "sire/modelos_onibus.html", {
        "form": form, "editando": instancia, "modelos": perfil.agencia.modelos_onibus.all(),
    })


@login_required
def locais_embarque(request, local_id=None):
    """EVO-RF-05: cadastro dos locais de embarque da agência (horário fica no pacote)."""
    perfil = exigir_perfil(request, TipoPerfil.AGENTE)
    if request.method == "POST" and request.POST.get("acao") == "excluir" and local_id:
        get_object_or_404(LocalEmbarque, pk=local_id, agencia=perfil.agencia).delete()
        messages.success(request, "Local removido do cadastro. Pacotes já criados não mudam.")
        return redirect("sire:locais_embarque")
    form = LocalEmbarqueForm(
        (request.POST if request.method == "POST" else None), agencia=perfil.agencia
    )
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Local de embarque cadastrado.")
        return redirect("sire:locais_embarque")
    return render(request, "sire/locais_embarque.html", {
        "form": form, "locais": perfil.agencia.locais_embarque.all(),
    })


@login_required
def mapa_assentos(request, id):
    """EVO-RF-04: o agente escolhe o ônibus do pacote (gera o mapa) ou remove o mapa."""
    perfil = exigir_perfil(request, TipoPerfil.AGENTE)
    garantir_modelos_padrao(perfil.agencia)
    excursao = get_object_or_404(Excursao, pk=id, agencia=perfil.agencia)
    form = EscolherOnibusForm(
        (request.POST if request.POST.get("acao") == "gerar" else None), agencia=perfil.agencia
    )
    if request.method == "POST":
        acao = request.POST.get("acao")
        with transaction.atomic():
            excursao = get_object_or_404(
                Excursao.objects.select_for_update(), pk=id, agencia=perfil.agencia
            )
            if acao == "gerar":
                if excursao.assentos.exists():
                    messages.error(request, "Este pacote já tem ônibus escolhido.")
                elif excursao.vagas_ocupadas():
                    messages.error(
                        request,
                        "Este pacote já tem reservas ou vendas sem poltrona. O ônibus só pode "
                        "ser escolhido antes da primeira venda.",
                    )
                elif not form.is_valid():
                    messages.error(request, "Escolha um modelo de ônibus.")
                else:
                    modelo = form.cleaned_data["modelo"]
                    criar_assentos(excursao, modelo)
                    excursao.capacidade = modelo.total
                    excursao.modelo_onibus = modelo
                    excursao.save(update_fields=["capacidade", "modelo_onibus"])
                    messages.success(
                        request,
                        f"Ônibus definido: {modelo}. A capacidade do pacote passou a ser "
                        f"{modelo.total} e cada reserva escolhe a sua poltrona.",
                    )
            elif acao == "remover":
                if (
                    excursao.reservas.filter(assento__isnull=False).exists()
                    or excursao.vendas_externas.filter(assento__isnull=False).exists()
                ):
                    messages.error(
                        request,
                        "Há poltronas vendidas. O mapa não pode ser removido.",
                    )
                else:
                    excursao.assentos.all().delete()
                    excursao.modelo_onibus = None
                    excursao.save(update_fields=["modelo_onibus"])
                    messages.success(request, "Mapa de assentos removido.")
        return redirect("sire:mapa_assentos", id=excursao.id)
    return render(
        request,
        "sire/mapa_assentos.html",
        {"excursao": excursao, "andares": fileiras_onibus(excursao), "form": form},
    )


@login_required
def vendas_externas(request, id, venda_id=None):
    """EVO-RF-07: vagas vendidas fora da plataforma ocupam vaga e poltrona."""
    perfil = exigir_perfil(request, TipoPerfil.AGENTE)
    excursao = get_object_or_404(Excursao, pk=id, agencia=perfil.agencia)
    if request.method == "POST" and request.POST.get("acao") == "liberar" and venda_id:
        with transaction.atomic():
            get_object_or_404(
                VendaExterna, pk=venda_id, excursao__agencia=perfil.agencia, excursao=excursao
            ).delete()
        messages.success(request, "Venda externa removida. A vaga e a poltrona foram liberadas.")
        return redirect("sire:vendas_externas", id=excursao.id)
    form = VendaExternaForm((request.POST if request.method == "POST" else None), excursao=excursao)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                # Mesmo bloqueio da reserva online: venda externa e reserva disputam
                # a mesma vaga/poltrona de forma serializada.
                excursao = get_object_or_404(
                    Excursao.objects.select_for_update(), pk=id, agencia=perfil.agencia
                )
                venda = form.save(commit=False)
                venda.excursao = excursao
                venda.registrada_por = request.user
                venda.full_clean()
                venda.save()
            messages.success(request, "Venda externa registrada. A vaga ficou bloqueada no SIRE.")
            return redirect("sire:vendas_externas", id=excursao.id)
        except ValidationError as erro:
            form.add_error(None, "; ".join(erro.messages))
        except IntegrityError:
            form.add_error(None, "Essa poltrona acabou de ser ocupada. Escolha outra.")
    return render(request, "sire/vendas_externas.html", {
        "excursao": excursao, "form": form, "andares": fileiras_onibus(excursao),
        "vendas": excursao.vendas_externas.select_related("ponto_embarque", "assento"),
    })


@login_required
def favoritos(request):
    """EVO-RF-09: lista de favoritos do passageiro, dentro de Minha conta."""
    exigir_perfil(request, TipoPerfil.PASSAGEIRO)
    lista = request.user.favoritos.select_related("excursao", "excursao__agencia")
    return render(request, "sire/favoritos.html", {"favoritos": lista})


@login_required
@require_POST
def alternar_favorito(request, id):
    """Coração: marca ou desmarca a excursão como favorita."""
    exigir_perfil(request, TipoPerfil.PASSAGEIRO)
    excursao = get_object_or_404(Excursao, pk=id)
    favorito = Favorito.objects.filter(usuario=request.user, excursao=excursao).first()
    if favorito:
        favorito.delete()
        messages.info(request, f"{excursao.titulo} saiu dos seus favoritos.")
    elif excursao.status == StatusExcursao.PUBLICADA:
        Favorito.objects.get_or_create(usuario=request.user, excursao=excursao)
        messages.success(request, f"{excursao.titulo} foi salva nos seus favoritos.")
    else:
        raise Http404
    destino = request.POST.get("next", "")
    if not url_has_allowed_host_and_scheme(
        destino, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        destino = reverse("sire:detalhe_excursao", args=[excursao.id])
    return HttpResponseRedirect(destino)


@login_required
def minhas_reservas(request):
    exigir_perfil(request, TipoPerfil.PASSAGEIRO)
    reservas = Reserva.objects.filter(passageiro=request.user).select_related(
        "excursao", "excursao__agencia", "ponto_embarque", "assento"
    )
    hoje = timezone.localdate()
    proximas, historico = [], []
    for reserva in reservas.prefetch_related("solicitacoes"):
        ativa = reserva.status in (StatusReserva.PENDENTE, StatusReserva.CONFIRMADA)
        if ativa and (reserva.excursao.data_retorno or reserva.excursao.data_saida) >= hoje:
            proximas.append(reserva)
        else:
            historico.append(reserva)
    proximas.sort(key=lambda r: (r.excursao.data_saida, r.pk))
    return render(request, "sire/minhas_reservas.html", {"reservas": reservas, "proximas": proximas, "historico": historico})


@login_required
def reservas_excursao(request, id):
    perfil = exigir_perfil(request, TipoPerfil.AGENTE)
    excursao = get_object_or_404(Excursao, pk=id, agencia=perfil.agencia)
    reservas = excursao.reservas.select_related("passageiro", "ponto_embarque", "assento")
    return render(
        request,
        "sire/reservas_excursao.html",
        {"excursao": excursao, "reservas": reservas,
         "vendas": excursao.vendas_externas.select_related("ponto_embarque", "assento")},
    )


@login_required
def passageiros_excursao(request, id):
    perfil = exigir_perfil(request, TipoPerfil.AGENTE)
    excursao = get_object_or_404(Excursao, pk=id, agencia=perfil.agencia)
    reservas = excursao.reservas.select_related("passageiro", "ponto_embarque", "assento")
    return render(
        request,
        "sire/passageiros_excursao.html",
        {"excursao": excursao, "reservas": reservas.filter(status=StatusReserva.CONFIRMADA),
         "vendas": excursao.vendas_externas.select_related("ponto_embarque", "assento")},
    )


@login_required
def reservas_recentes_agencia(request):
    """EVO-RES-01: consulta de reservas da agência, sem operações financeiras."""
    from django import forms
    from django.core.paginator import Paginator

    perfil = exigir_perfil(request, TipoPerfil.AGENTE)
    excursoes = Excursao.objects.filter(agencia_id=perfil.agencia_id).order_by(
        "data_saida", "titulo", "id"
    )

    class FiltroReservasForm(forms.Form):
        excursao = forms.ModelChoiceField(
            label="Viagem", queryset=excursoes, required=False,
            empty_label="Todas as viagens",
        )

        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.fields["excursao"].label_from_instance = (
                lambda e: f"{e.titulo} — {e.data_saida:%d/%m/%Y}"
            )

    filtro = FiltroReservasForm(request.GET)
    reservas = Reserva.objects.filter(
        excursao__agencia_id=perfil.agencia_id
    ).select_related("excursao", "passageiro", "ponto_embarque", "assento").order_by(
        "-data_reserva", "-id"
    )
    excursao_id = ""
    if filtro.is_valid():
        excursao = filtro.cleaned_data["excursao"]
        if excursao:
            excursao_id = excursao.pk
            reservas = reservas.filter(excursao_id=excursao_id)
    else:
        # Identificadores inválidos ou de outra agência nunca retornam dados.
        reservas = reservas.none()
    pagina = Paginator(reservas, 20).get_page(request.GET.get("page"))
    return render(request, "sire/reservas_recentes_agencia.html", {
        "agencia": perfil.agencia,
        "filtro": filtro,
        "pagina": pagina,
        "excursao_id": excursao_id,
    })

def _consulta_reserva(request, pk, agente=False):
    if agente:
        perfil = exigir_perfil(request, TipoPerfil.AGENTE)
        return get_object_or_404(Reserva.objects.select_related("excursao", "passageiro", "ponto_embarque", "assento"), pk=pk, excursao__agencia_id=perfil.agencia_id)
    exigir_perfil(request, TipoPerfil.PASSAGEIRO)
    return get_object_or_404(Reserva.objects.select_related("excursao", "passageiro", "ponto_embarque", "assento"), pk=pk, passageiro=request.user)


@login_required
def detalhe_reserva(request, pk):
    reserva = _consulta_reserva(request, pk)
    return render(request, "sire/detalhe_reserva.html", {
        "reserva": reserva, "solicitacoes": reserva.solicitacoes.all(),
        "pendente": reserva.solicitacoes.filter(estado="PENDENTE").first(),
        "futura": reserva.excursao.data_saida > timezone.localdate(),
        "embarques": reserva.excursao.pontos_embarque.exclude(pk=reserva.ponto_embarque_id),
    })


@login_required
def analisar_reserva(request, pk):
    reserva = _consulta_reserva(request, pk, agente=True)
    return render(request, "sire/analisar_reserva.html", {
        "reserva": reserva, "solicitacoes": reserva.solicitacoes.all(),
        "futura": reserva.excursao.data_saida >= timezone.localdate(),
    })


def _motivo(request):
    return request.POST.get("motivo", "").strip()


@login_required
@require_POST
def decidir_reserva(request, pk):
    inicial = _consulta_reserva(request, pk, agente=True)
    acao = request.POST.get("acao")
    motivo = _motivo(request)
    with transaction.atomic():
        Excursao.objects.select_for_update().get(pk=inicial.excursao_id)
        reserva = Reserva.objects.select_for_update().get(pk=pk)
        if reserva.status != StatusReserva.PENDENTE or reserva.excursao.data_saida < timezone.localdate():
            messages.error(request, "Solicitação não está disponível para decisão.")
        elif acao == "aprovar":
            reserva.status = StatusReserva.CONFIRMADA
            reserva.save(update_fields=["status"])
            messages.success(request, "Reserva aprovada.")
        elif acao == "recusar" and 0 < len(motivo) <= 500:
            reserva.status = StatusReserva.RECUSADA
            reserva.motivo_decisao = motivo
            reserva.liberar_assento()
            reserva.save(update_fields=["status", "motivo_decisao", "assento", "assento_liberado"])
            messages.success(request, "Reserva recusada e vaga liberada.")
        else:
            messages.error(request, "Informe um motivo de até 500 caracteres para recusar.")
    return redirect("sire:analisar_reserva", pk=pk)


@login_required
@require_POST
def solicitar_reserva(request, pk):
    inicial = _consulta_reserva(request, pk)
    acao = request.POST.get("acao")
    motivo = _motivo(request)
    with transaction.atomic():
        Excursao.objects.select_for_update().get(pk=inicial.excursao_id)
        reserva = Reserva.objects.select_for_update().get(pk=pk)
        if reserva.excursao.data_saida <= timezone.localdate():
            messages.error(request, "Para viagens em andamento ou próximas da saída, consulte a agência.")
        elif acao == "retirar" and reserva.status == StatusReserva.PENDENTE:
            reserva.status = StatusReserva.CANCELADA
            reserva.motivo_decisao = "Pedido retirado pelo passageiro."
            reserva.liberar_assento()
            reserva.save(update_fields=["status","motivo_decisao","assento","assento_liberado"])
            messages.success(request, "Pedido retirado e vaga liberada.")
        elif acao == "retirar_solicitacao":
            n = reserva.solicitacoes.filter(estado="PENDENTE").update(estado="RETIRADA", decidida_em=timezone.now())
            if n:
                messages.success(request, "Solicitação retirada; reserva original mantida.")
        elif reserva.status == StatusReserva.CONFIRMADA and acao in ("CANCELAMENTO","ALTERACAO"):
            if reserva.solicitacoes.filter(estado="PENDENTE").exists():
                messages.error(request, "Já existe uma solicitação em análise.")
            elif not 0 < len(motivo) <= 500:
                messages.error(request, "Informe o motivo, com até 500 caracteres.")
            else:
                novo = None
                if acao == "ALTERACAO":
                    valor = request.POST.get("embarque", "")
                    if valor.isascii() and valor.isdigit() and len(valor) <= 18:
                        novo = reserva.excursao.pontos_embarque.exclude(pk=reserva.ponto_embarque_id).filter(pk=int(valor)).first()
                if acao == "ALTERACAO" and novo is None:
                    messages.error(request, "Selecione outro ponto de embarque desta viagem.")
                else:
                    SolicitacaoReserva.objects.create(reserva=reserva, tipo=acao, motivo=motivo, novo_embarque=novo)
                    messages.success(request, "Solicitação enviada à agência. Sua reserva continua válida enquanto estiver em análise.")
        else:
            messages.error(request, "Ação indisponível para esta reserva.")
    return redirect("sire:detalhe_reserva", pk=pk)


@login_required
@require_POST
def decidir_solicitacao(request, pk, sid):
    inicial = _consulta_reserva(request, pk, agente=True)
    acao = request.POST.get("acao")
    motivo = _motivo(request)
    with transaction.atomic():
        Excursao.objects.select_for_update().get(pk=inicial.excursao_id)
        reserva = Reserva.objects.select_for_update().get(pk=pk)
        pedido = get_object_or_404(SolicitacaoReserva.objects.select_for_update(), pk=sid, reserva=reserva)
        if pedido.estado != "PENDENTE" or reserva.status != StatusReserva.CONFIRMADA or reserva.excursao.data_saida <= timezone.localdate():
            messages.error(request, "Solicitação não está disponível para decisão.")
        elif acao == "recusar" and 0 < len(motivo) <= 500:
            pedido.estado = "RECUSADA"
            pedido.resposta = motivo
            pedido.decidida_em = timezone.now()
            pedido.decidida_por = request.user
            pedido.save()
            messages.success(request, "Solicitação respondida; reserva original mantida.")
        elif acao == "aprovar":
            if pedido.tipo == "CANCELAMENTO":
                reserva.status = StatusReserva.CANCELADA
                reserva.motivo_decisao = "Cancelamento aceito pela agência."
                reserva.liberar_assento()
                reserva.save(update_fields=["status","motivo_decisao","assento","assento_liberado"])
            elif pedido.tipo == "ALTERACAO" and pedido.novo_embarque and pedido.novo_embarque.excursao_id == reserva.excursao_id:
                reserva.ponto_embarque = pedido.novo_embarque
                reserva.save(update_fields=["ponto_embarque"])
            else:
                messages.error(request, "Solicitação inválida.")
                return redirect("sire:analisar_reserva", pk=pk)
            pedido.estado = "ACEITA"
            pedido.resposta = motivo[:500]
            pedido.decidida_em = timezone.now()
            pedido.decidida_por = request.user
            pedido.save()
            messages.success(request, "Solicitação aceita. Nenhum valor financeiro foi movimentado.")
        else:
            messages.error(request, "Informe o motivo da recusa.")
    return redirect("sire:analisar_reserva", pk=pk)

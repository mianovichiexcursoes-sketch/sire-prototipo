"""EVO-RF-10 (lista ANTT/ARTESP e comprovação da viagem) e EVO-RF-11 (aprovação de agências)."""

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from . import lista_oficial
from .forms import (
    AnaliseAgenciaForm,
    CadastroAgenciaForm,
    ComprovacaoViagemForm,
    ComprovanteAgenciaForm,
    DadosAgenciaForm,
)
from .models import (
    Agencia,
    ComprovacaoViagem,
    ComprovanteAgencia,
    Excursao,
    SituacaoComprovante,
    StatusAgencia,
    TipoComprovante,
    TipoPerfil,
)
from .views import exigir_perfil


def resposta_arquivo(objeto):
    """Entrega um arquivo privado como download (nunca exibido como página)."""
    resposta = HttpResponse(bytes(objeto.arquivo), content_type=objeto.tipo_arquivo)
    nome = "".join(c for c in objeto.nome_arquivo if c.isalnum() or c in "._- ") or "arquivo"
    resposta["Content-Disposition"] = f'attachment; filename="{nome}"'
    resposta["X-Content-Type-Options"] = "nosniff"
    resposta["Cache-Control"] = "private, no-store"
    return resposta


def exigir_administrador(request):
    if not (request.user.is_authenticated and request.user.is_staff):
        raise PermissionDenied("Área do administrador.")


# ----------------------------- EVO-RF-10 ------------------------------------


@login_required
def lista_oficial_view(request, id):
    perfil = exigir_perfil(request, TipoPerfil.AGENTE)
    excursao = get_object_or_404(Excursao, pk=id, agencia=perfil.agencia)
    itens = lista_oficial.linhas(excursao)
    pendentes = [i for i in itens if i["pendencias"]]
    comprovacao = getattr(excursao, "comprovacao", None)
    form = ComprovacaoViagemForm(
        request.POST or None, request.FILES or None,
        initial={"orgao": comprovacao.orgao, "numero": comprovacao.numero} if comprovacao else None,
    )
    if request.method == "POST":
        if pendentes:
            messages.error(request, "Complete os dados pendentes antes de registrar a comprovação.")
        elif not itens:
            messages.error(request, "A excursão ainda não tem passageiros.")
        elif form.is_valid():
            with transaction.atomic():
                registro = comprovacao or ComprovacaoViagem(excursao=excursao)
                registro.orgao = form.cleaned_data["orgao"]
                registro.numero = form.cleaned_data["numero"].strip()
                form.preencher_arquivo(registro)
                registro.assinatura_lista = lista_oficial.assinatura(itens)
                registro.passageiros_na_lista = len(itens)
                registro.enviada_por = request.user
                registro.save()
            messages.success(request, "Comprovação registrada com a lista atual de passageiros.")
            return redirect("sire:lista_oficial", id=excursao.id)
    return render(request, "sire/lista_oficial.html", {
        "excursao": excursao, "itens": itens, "pendentes": pendentes, "form": form,
        "comprovacao": comprovacao, "situacao": lista_oficial.situacao(excursao, itens),
    })


@login_required
def lista_oficial_csv(request, id):
    perfil = exigir_perfil(request, TipoPerfil.AGENTE)
    excursao = get_object_or_404(Excursao, pk=id, agencia=perfil.agencia)
    conteudo = lista_oficial.csv_da_lista(excursao, lista_oficial.linhas(excursao))
    resposta = HttpResponse(conteudo, content_type="text/csv; charset=utf-8")
    resposta["Content-Disposition"] = f'attachment; filename="passageiros-excursao-{excursao.id}.csv"'
    resposta["Cache-Control"] = "private, no-store"
    return resposta


@login_required
def baixar_comprovacao(request, id):
    perfil = exigir_perfil(request, TipoPerfil.AGENTE)
    excursao = get_object_or_404(Excursao, pk=id, agencia=perfil.agencia)
    return resposta_arquivo(get_object_or_404(ComprovacaoViagem, excursao=excursao))


# ----------------------------- EVO-RF-11 ------------------------------------


def cadastro_agencia(request):
    """Autocadastro público da agência; depois ela envia os comprovantes."""
    form = CadastroAgenciaForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        usuario = form.save()
        login(request, usuario, backend="django.contrib.auth.backends.ModelBackend")
        messages.success(
            request,
            "Agência cadastrada. Agora envie os comprovantes para a análise do administrador.",
        )
        return redirect("sire:verificacao_agencia")
    return render(request, "sire/cadastro_agencia.html", {"form": form})


@login_required
def verificacao_agencia(request):
    perfil = exigir_perfil(request, TipoPerfil.AGENTE)
    agencia = perfil.agencia
    editavel = agencia.status in (StatusAgencia.EM_CADASTRO, StatusAgencia.CORRECAO)
    acao = request.POST.get("acao")
    dados_form = DadosAgenciaForm(request.POST if acao == "dados" else None, instance=agencia)
    comprovante_form = ComprovanteAgenciaForm(
        request.POST if acao == "comprovante" else None,
        request.FILES if acao == "comprovante" else None,
    )
    if request.method == "POST":
        if not editavel:
            messages.error(request, "Os dados estão em análise ou já foram analisados.")
            return redirect("sire:verificacao_agencia")
        if acao == "dados" and dados_form.is_valid():
            dados_form.save()
            messages.success(request, "Dados da agência salvos.")
            return redirect("sire:verificacao_agencia")
        if acao == "comprovante" and comprovante_form.is_valid():
            comprovante = comprovante_form.save(commit=False)
            comprovante.agencia = agencia
            comprovante_form.preencher_arquivo(comprovante)
            comprovante.save()
            messages.success(request, f"{comprovante.get_tipo_display()} enviado.")
            return redirect("sire:verificacao_agencia")
        if acao == "remover":
            get_object_or_404(
                ComprovanteAgencia, pk=request.POST.get("comprovante"), agencia=agencia
            ).delete()
            messages.info(request, "Comprovante removido.")
            return redirect("sire:verificacao_agencia")
        if acao == "enviar":
            faltas = agencia.pendencias_envio()
            if faltas:
                messages.error(request, "Ainda falta: " + "; ".join(faltas) + ".")
            else:
                with transaction.atomic():
                    agencia.comprovantes.filter(situacao=SituacaoComprovante.RECUSADO).delete()
                    agencia.status = StatusAgencia.EM_ANALISE
                    agencia.enviada_em = timezone.now()
                    agencia.save(update_fields=["status", "enviada_em"])
                messages.success(request, "Enviado para análise. Você verá o resultado aqui.")
            return redirect("sire:verificacao_agencia")
    # Recusado ou vencido não conta: precisa ser reenviado.
    tipos_enviados = {
        c.tipo for c in agencia.comprovantes.all()
        if c.situacao != SituacaoComprovante.RECUSADO and not c.vencido
    }
    checklist = [
        ("Dados da agência (CNPJ, Cadastur, responsável)", bool(agencia.cnpj and agencia.cadastur and agencia.responsavel)),
        ("Certificado do Cadastur", TipoComprovante.CADASTUR in tipos_enviados),
        ("ANTT (TAF) ou ARTESP (registro de fretamento)", bool(tipos_enviados & {TipoComprovante.ANTT, TipoComprovante.ARTESP})),
        ("Documento do ônibus (CRLV)", TipoComprovante.CRLV in tipos_enviados),
    ]
    return render(request, "sire/verificacao_agencia.html", {
        "agencia": agencia, "editavel": editavel, "dados_form": dados_form,
        "comprovante_form": comprovante_form, "checklist": checklist,
        "comprovantes": agencia.comprovantes.all(),
        "concluidos": sum(1 for _, ok in checklist if ok),
    })


@login_required
def baixar_comprovante(request, comprovante_id):
    comprovante = get_object_or_404(ComprovanteAgencia, pk=comprovante_id)
    if not request.user.is_staff:
        perfil = exigir_perfil(request, TipoPerfil.AGENTE)
        if perfil.agencia_id != comprovante.agencia_id:
            raise PermissionDenied("Comprovante de outra agência.")
    return resposta_arquivo(comprovante)


@login_required
def adm_agencias(request):
    exigir_administrador(request)
    agencias = Agencia.objects.order_by("status", "-enviada_em", "nome")
    return render(request, "sire/adm_agencias.html", {
        "em_analise": agencias.filter(status=StatusAgencia.EM_ANALISE),
        "demais": agencias.exclude(status=StatusAgencia.EM_ANALISE),
    })


@login_required
def adm_agencia(request, agencia_id):
    exigir_administrador(request)
    agencia = get_object_or_404(Agencia, pk=agencia_id)
    form = AnaliseAgenciaForm(request.POST if request.POST.get("acao") == "decidir" else None)
    if request.method == "POST":
        acao = request.POST.get("acao")
        if acao in ("aceitar", "recusar"):
            comprovante = get_object_or_404(
                ComprovanteAgencia, pk=request.POST.get("comprovante"), agencia=agencia
            )
            motivo = request.POST.get("motivo", "").strip()[:300]
            if acao == "recusar" and not motivo:
                messages.error(request, "Informe o motivo da recusa do documento.")
            else:
                comprovante.situacao = (
                    SituacaoComprovante.ACEITO if acao == "aceitar" else SituacaoComprovante.RECUSADO
                )
                comprovante.motivo = "" if acao == "aceitar" else motivo
                comprovante.save(update_fields=["situacao", "motivo"])
            return redirect("sire:adm_agencia", agencia_id=agencia.id)
        if acao == "decidir" and form.is_valid():
            decisao = form.cleaned_data["decisao"]
            if decisao == "aprovar":
                obrigatorios = agencia.comprovantes.exclude(situacao=SituacaoComprovante.ACEITO)
                if obrigatorios.exists() or agencia.pendencias_envio():
                    messages.error(
                        request,
                        "Para aprovar, aceite todos os comprovantes e confira se nada está faltando.",
                    )
                    return redirect("sire:adm_agencia", agencia_id=agencia.id)
            agencia.status = {
                "aprovar": StatusAgencia.APROVADA,
                "correcao": StatusAgencia.CORRECAO,
                "reprovar": StatusAgencia.REPROVADA,
            }[decisao]
            agencia.parecer = form.cleaned_data["parecer"].strip()
            agencia.analisada_em = timezone.now()
            agencia.analisada_por = request.user
            agencia.save(update_fields=["status", "parecer", "analisada_em", "analisada_por"])
            messages.success(request, f"{agencia}: {agencia.get_status_display()}.")
            return redirect("sire:adm_agencias")
    return render(request, "sire/adm_agencia.html", {
        "agencia": agencia, "form": form, "comprovantes": agencia.comprovantes.all(),
        "faltas": agencia.pendencias_envio(),
    })

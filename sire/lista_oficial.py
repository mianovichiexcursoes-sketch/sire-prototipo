"""EVO-RF-10: relação de passageiros para a ANTT/ARTESP.

Monta, a partir das reservas e das vendas externas, a lista que a agência usa
para pedir a licença de viagem (ANTT) ou fazer o comunicado (ARTESP). Campos com
base no estudo docs/ESTUDO_REGULATORIO_E_APROVACAO.md: nome com sobrenome,
documento de identificação com órgão emissor, CPF, nascimento, embarque e
poltrona. O SIRE não envia nada aos órgãos.
"""

import csv
import hashlib
import io
import unicodedata

from .models import formatar_cpf


def _pendencias(nome, nascimento, rg, orgao, cpf):
    faltas = []
    if len((nome or "").split()) < 2:
        faltas.append("nome completo")
    if not nascimento:
        faltas.append("nascimento")
    if not ((rg and orgao) or cpf):
        faltas.append("RG com órgão emissor ou CPF")
    return faltas


def linhas(excursao):
    """Uma linha por vaga ocupada, ordenada pela poltrona (ou pela ordem de entrada)."""
    itens = []
    reservas = excursao.reservas.select_related("passageiro", "passageiro__perfil", "ponto_embarque", "assento")
    for r in reservas:
        nome = r.nome_viajante or r.passageiro.get_full_name()
        nascimento = r.nascimento_viajante
        itens.append({
            "origem": f"Reserva nº {r.id}" + (" (comprador)" if r.titular else ""),
            "nome": nome, "nascimento": nascimento, "rg": r.rg_numero, "orgao": r.rg_orgao,
            "cpf": r.cpf, "telefone": r.telefone_viajante,
            "embarque": str(r.ponto_embarque), "poltrona": r.assento.numero if r.assento else None,
            "chave": (0, r.id),
        })
    for v in excursao.vendas_externas.select_related("ponto_embarque", "assento"):
        itens.append({
            "origem": "Venda externa", "nome": v.nome_passageiro, "nascimento": v.nascimento,
            "rg": v.rg_numero, "orgao": v.rg_orgao, "cpf": v.cpf, "telefone": "",
            "embarque": str(v.ponto_embarque or "—"),
            "poltrona": v.assento.numero if v.assento else None, "chave": (1, v.id),
        })
    itens.sort(key=lambda i: (i["poltrona"] is None, i["poltrona"] or 0, i["chave"]))
    for ordem, item in enumerate(itens, start=1):
        item["ordem"] = ordem
        item["cpf_formatado"] = formatar_cpf(item["cpf"])
        item["pendencias"] = _pendencias(
            item["nome"], item["nascimento"], item["rg"], item["orgao"], item["cpf"]
        )
    return itens


def assinatura(itens):
    """Resumo da lista: muda se entrar/sair alguém ou se um dado for corrigido."""
    texto = "|".join(
        f'{i["nome"]};{i["nascimento"]};{i["rg"]};{i["orgao"]};{i["cpf"]};{i["poltrona"]};{i["embarque"]}'
        for i in itens
    )
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def situacao(excursao, itens=None):
    """Estado da comprovação da viagem: sem_passageiros, pendente, em_dia ou desatualizada."""
    itens = linhas(excursao) if itens is None else itens
    comprovacao = getattr(excursao, "comprovacao", None)
    if comprovacao is None:
        return "pendente" if itens else "sem_passageiros"
    return "em_dia" if comprovacao.assinatura_lista == assinatura(itens) else "desatualizada"


def _celula_textual_segura(valor):
    """CR-SEG-CSV-01: exporta entradas de fórmula como texto, sem mudar o banco.

    Limita o risco na exportação original; não garante o comportamento de
    planilhas que removem escapes ao salvar e reabrir o CSV.
    """
    if isinstance(valor, str):
        inicio = unicodedata.normalize("NFKC", valor).lstrip()
        if inicio.startswith(("=", "+", "-", "@", "\x00")) or valor.startswith(("\t", "\r", "\n")):
            return "'" + valor
    return valor


def csv_da_lista(excursao, itens):
    saida = io.StringIO()
    escritor = csv.writer(saida, delimiter=";")
    def escrever(valores):
        escritor.writerow([_celula_textual_segura(v) for v in valores])

    escrever([f"Relação de passageiros — {excursao.titulo}"])
    escrever([
        f"Agência: {excursao.agencia}", f"Destino: {excursao.destino}",
        f"Saída: {excursao.data_saida:%d/%m/%Y}",
    ])
    escrever([
        "Ordem", "Nome completo", "Nascimento", "RG", "Órgão emissor", "CPF",
        "Embarque", "Poltrona", "Origem", "Pendências",
    ])
    for i in itens:
        escrever([
            i["ordem"], i["nome"], i["nascimento"].strftime("%d/%m/%Y") if i["nascimento"] else "",
            i["rg"], i["orgao"], i["cpf_formatado"], i["embarque"],
            f'{i["poltrona"]:02d}' if i["poltrona"] else "", i["origem"],
            ", ".join(i["pendencias"]),
        ])
    # BOM para o Excel abrir os acentos corretamente.
    return "﻿" + saida.getvalue()

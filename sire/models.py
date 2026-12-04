"""Entidades da baseline ER-SIRE 2.1 e suas extensões. Usuário: User do Django."""

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models


class StatusAgencia(models.TextChoices):
    """EVO-RF-11: ciclo de verificação da agência (como a revisão de anúncios)."""

    EM_CADASTRO = "EM_CADASTRO", "Em cadastro"
    EM_ANALISE = "EM_ANALISE", "Em análise"
    CORRECAO = "CORRECAO", "Correção solicitada"
    APROVADA = "APROVADA", "Aprovada"
    REPROVADA = "REPROVADA", "Reprovada"


class Agencia(models.Model):
    nome = models.CharField(max_length=150)
    # EVO-RF-11. O padrão APROVADA mantém a baseline (agências pré-cadastradas
    # pela administração já operam); o autocadastro público começa EM_CADASTRO.
    status = models.CharField(
        max_length=12, choices=StatusAgencia.choices, default=StatusAgencia.APROVADA
    )
    cnpj = models.CharField("CNPJ", max_length=14, blank=True)
    cadastur = models.CharField("número do Cadastur", max_length=30, blank=True)
    responsavel = models.CharField("responsável", max_length=120, blank=True)
    telefone = models.CharField(max_length=20, blank=True)
    email = models.EmailField("e-mail", blank=True)
    enviada_em = models.DateTimeField("enviada para análise em", null=True, blank=True)
    analisada_em = models.DateTimeField(null=True, blank=True)
    analisada_por = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    parecer = models.TextField("parecer do administrador", blank=True)

    class Meta:
        db_table = "sire_agencia"
        constraints = [
            # EVO-RF-11: o mesmo CNPJ não cadastra duas agências.
            models.UniqueConstraint(
                fields=["cnpj"], condition=~models.Q(cnpj=""), name="agencia_cnpj_unico"
            ),
        ]

    def __str__(self):
        return self.nome

    @property
    def aprovada(self):
        return self.status == StatusAgencia.APROVADA

    @property
    def cnpj_formatado(self):
        c = self.cnpj or ""
        return f"{c[:2]}.{c[2:5]}.{c[5:8]}/{c[8:12]}-{c[12:]}" if len(c) == 14 else c

    def pendencias_envio(self):
        """O que falta para enviar à análise (comprovantes obrigatórios e validade)."""
        from datetime import date

        tipos = {
            c.tipo for c in self.comprovantes.all()
            if c.situacao != SituacaoComprovante.RECUSADO
            and (c.validade is None or c.validade >= date.today())
        }
        faltas = []
        if TipoComprovante.CADASTUR not in tipos:
            faltas.append("Certificado do Cadastur")
        if not tipos & {TipoComprovante.ANTT, TipoComprovante.ARTESP}:
            faltas.append("Autorização da ANTT (TAF) ou registro de fretamento da ARTESP")
        if TipoComprovante.CRLV not in tipos:
            faltas.append("Documento do ônibus (CRLV)")
        if not (self.cnpj and self.cadastur and self.responsavel):
            faltas.append("Dados da agência: CNPJ, número do Cadastur e responsável")
        return faltas


class TipoComprovante(models.TextChoices):
    CADASTUR = "CADASTUR", "Certificado do Cadastur"
    ANTT = "ANTT", "ANTT — Termo de Autorização de Fretamento (TAF)"
    ARTESP = "ARTESP", "ARTESP — registro de fretamento"
    CRLV = "CRLV", "Documento do ônibus (CRLV)"
    CSV = "CSV", "Certificado de Segurança Veicular (CSV)"
    SEGURO = "SEGURO", "Apólice de seguro de responsabilidade civil"


class SituacaoComprovante(models.TextChoices):
    PENDENTE = "PENDENTE", "Aguardando análise"
    ACEITO = "ACEITO", "Aceito"
    RECUSADO = "RECUSADO", "Recusado"


class ArquivoPrivado(models.Model):
    """Arquivo guardado no banco (não fica público). Até 5 MB: PDF, JPG ou PNG."""

    arquivo = models.BinaryField(editable=False)
    nome_arquivo = models.CharField(max_length=150)
    tipo_arquivo = models.CharField(max_length=40)

    class Meta:
        abstract = True


class ComprovanteAgencia(ArquivoPrivado):
    """EVO-RF-11: documento enviado pela agência para a verificação."""

    agencia = models.ForeignKey(Agencia, on_delete=models.CASCADE, related_name="comprovantes")
    tipo = models.CharField(max_length=10, choices=TipoComprovante.choices)
    numero = models.CharField("número do documento", max_length=60)
    validade = models.DateField("válido até", null=True, blank=True)
    enviado_em = models.DateTimeField(auto_now_add=True)
    situacao = models.CharField(
        max_length=10, choices=SituacaoComprovante.choices, default=SituacaoComprovante.PENDENTE
    )
    motivo = models.CharField("motivo da recusa", max_length=300, blank=True)

    class Meta:
        db_table = "sire_comprovante_agencia"
        ordering = ("tipo", "-enviado_em")

    @property
    def vencido(self):
        from datetime import date

        return self.validade is not None and self.validade < date.today()

    def __str__(self):
        return f"{self.get_tipo_display()} — {self.agencia}"


class TipoPerfil(models.TextChoices):
    PASSAGEIRO = "PASSAGEIRO", "Passageiro"
    AGENTE = "AGENTE", "Agente"


class PerfilUsuario(models.Model):
    usuario = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="perfil"
    )
    tipo = models.CharField(max_length=20, choices=TipoPerfil.choices)
    agencia = models.ForeignKey(
        Agencia, null=True, blank=True, on_delete=models.PROTECT
    )
    # Extensão posterior à baseline ER-SIRE 2.1 (migration 0005). Opcional no
    # banco para não invalidar contas anteriores e contas de agente; o
    # formulário de cadastro do passageiro é que a exige.
    data_nascimento = models.DateField("data de nascimento", null=True, blank=True)

    class Meta:
        db_table = "sire_perfil_usuario"
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(tipo="AGENTE", agencia__isnull=False)
                    | models.Q(tipo="PASSAGEIRO", agencia__isnull=True)
                ),
                name="perfil_agencia_compativel",
            )
        ]

    def clean(self):
        if self.tipo == TipoPerfil.AGENTE and not self.agencia_id:
            raise ValidationError(
                {"agencia": "Agente deve estar vinculado a uma agência."}
            )
        if self.tipo == TipoPerfil.PASSAGEIRO and self.agencia_id:
            raise ValidationError(
                {"agencia": "Passageiro deve permanecer sem agência."}
            )

    def __str__(self):
        return f"{self.usuario} — {self.get_tipo_display()}"


def somente_digitos(valor):
    return "".join(c for c in (valor or "") if c.isdigit())


def normalizar_rg(numero):
    """RG: dígitos e a letra X (dígito verificador de alguns estados), sem pontuação."""
    return "".join(c for c in (numero or "").strip().upper() if c.isdigit() or c == "X")


def normalizar_orgao(orgao):
    """Órgão emissor e UF, ex.: SSP/SP. Maiúsculas, sem espaços extras."""
    return " ".join((orgao or "").upper().split())


def cpf_valido(cpf):
    cpf = somente_digitos(cpf)
    if len(cpf) != 11 or cpf == cpf[0] * 11:
        return False
    for tamanho in (9, 10):
        soma = sum(int(cpf[i]) * (tamanho + 1 - i) for i in range(tamanho))
        digito = (soma * 10) % 11 % 10
        if digito != int(cpf[tamanho]):
            return False
    return True


def formatar_cpf(cpf):
    return f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:]}" if len(cpf or "") == 11 else (cpf or "")


def mascarar_cpf(cpf):
    """Privacidade: mostra só o fim do CPF (***.***.789-01)."""
    return f"***.***.{cpf[6:9]}-{cpf[9:]}" if len(cpf or "") == 11 else ""


def mascarar_rg(rg):
    return ("*" * max(len(rg) - 4, 0) + rg[-4:]) if rg else ""


def validar_documentos(rg, orgao, cpf, exigir_rg_e_cpf):
    """EVO-RF-08 revisado. Devolve dicionário campo -> mensagem.

    Titular (quem compra): RG com órgão emissor E CPF. Acompanhante: RG com
    órgão emissor OU CPF. Formatos: CPF com dígitos verificadores; RG de 5 a 14.
    """
    erros = {}
    if cpf and not cpf_valido(cpf):
        erros["cpf"] = "CPF inválido. Confira os números."
    if rg and not 5 <= len(rg) <= 14:
        erros["rg_numero"] = "RG inválido. Confira os números."
    if rg and not orgao:
        erros["rg_orgao"] = "Informe o órgão emissor do RG (ex.: SSP/SP)."
    if exigir_rg_e_cpf:
        if not rg:
            erros.setdefault("rg_numero", "Quem compra precisa informar o RG.")
        if not cpf:
            erros.setdefault("cpf", "Quem compra precisa informar o CPF.")
    elif not rg and not cpf:
        erros["rg_numero"] = "Informe o RG (com órgão emissor) ou o CPF de quem vai viajar."
    return erros


def documento_ja_usado(excursao_id, rg, cpf, reserva_id=None, venda_id=None):
    """A mesma pessoa (mesmo RG ou CPF) não ocupa duas vagas da mesma excursão."""
    filtro = models.Q()
    if rg:
        filtro |= models.Q(rg_numero=rg)
    if cpf:
        filtro |= models.Q(cpf=cpf)
    if not filtro:
        return False
    reservas = Reserva.objects.filter(filtro, excursao_id=excursao_id).exclude(pk=reserva_id)
    vendas = VendaExterna.objects.filter(filtro, excursao_id=excursao_id).exclude(pk=venda_id)
    return reservas.exists() or vendas.exists()


class StatusExcursao(models.TextChoices):
    RASCUNHO = "RASCUNHO", "Rascunho"
    PUBLICADA = "PUBLICADA", "Publicada"


class TipoPacote(models.TextChoices):
    BATE_VOLTA = "BATE_VOLTA", "Bate e volta"
    COM_HOSPEDAGEM = "COM_HOSPEDAGEM", "Com hospedagem"


class CategoriaViagem(models.TextChoices):
    PRAIA = "PRAIA", "Praias"
    CACHOEIRA = "CACHOEIRA", "Cachoeiras"
    MONTANHA = "MONTANHA", "Montanhas e serra"
    TRILHA = "TRILHA", "Trilhas e aventura"
    GRUTA = "GRUTA", "Cavernas e grutas"
    PARQUE = "PARQUE", "Parques e diversão"
    CULTURA = "CULTURA", "Cultura e gastronomia"
    RELAXAR = "RELAXAR", "Relaxamento e natureza"
    RELIGIOSO = "RELIGIOSO", "Turismo religioso"
    EVENTO = "EVENTO", "Eventos e shows"


class Excursao(models.Model):
    titulo = models.CharField(max_length=200)
    destino = models.CharField(max_length=150)
    tipo_pacote = models.CharField(
        "tipo de pacote",
        max_length=20,
        choices=TipoPacote.choices,
        blank=True,
        null=True,
    )
    categoria = models.CharField(
        "categoria da viagem", max_length=20, choices=CategoriaViagem.choices,
        blank=True, default="",
    )
    descricao = models.TextField("Descrição do pacote", blank=True, default="")
    roteiro = models.TextField("Roteiro da viagem", blank=True, default="")
    inclusos = models.TextField("Itens inclusos (um por linha)", blank=True, default="")
    data_saida = models.DateField()
    data_retorno = models.DateField(null=True, blank=True)
    valor = models.DecimalField(max_digits=10, decimal_places=2)
    capacidade = models.PositiveIntegerField()
    status = models.CharField(
        max_length=20, choices=StatusExcursao.choices, default=StatusExcursao.RASCUNHO
    )
    agencia = models.ForeignKey(Agencia, on_delete=models.PROTECT)
    # EVO-RF-04: modelo de ônibus escolhido no pacote (o mapa é copiado em Assento).
    modelo_onibus = models.ForeignKey(
        "ModeloOnibus", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="excursoes", verbose_name="modelo de ônibus",
    )

    class Meta:
        db_table = "sire_excursao"
        ordering = ("data_saida", "id")
        constraints = [
            models.CheckConstraint(
                condition=models.Q(capacidade__gt=0), name="capacidade_positiva"
            ),
            models.CheckConstraint(
                condition=models.Q(valor__gte=0), name="valor_nao_negativo"
            ),
            models.CheckConstraint(
                condition=models.Q(status__in=["RASCUNHO", "PUBLICADA"]),
                name="status_excursao_valido",
            ),
        ]

    def clean(self):
        erros = {}
        if (
            self.data_retorno
            and self.data_saida
            and self.data_retorno < self.data_saida
        ):
            erros["data_retorno"] = "Retorno não pode ser anterior à saída."
        if self.capacidade is not None and self.capacidade <= 0:
            erros["capacidade"] = "Informe capacidade maior que zero."
        if self.valor is not None and self.valor < 0:
            erros["valor"] = "Valor não pode ser negativo."
        if (
            self.pk
            and self.capacidade is not None
            and self.capacidade < self.vagas_ocupadas()
        ):
            erros["capacidade"] = (
                "Capacidade não pode ser menor que as reservas existentes."
            )
        if (
            self.pk
            and self.capacidade is not None
            and self.assentos.exists()
            and self.capacidade != self.assentos.count()
        ):
            erros["capacidade"] = (
                "Esta excursão tem mapa de assentos. Remova o mapa antes de mudar a capacidade."
            )
        if erros:
            raise ValidationError(erros)

    def vagas_ocupadas(self):
        """Reservas da plataforma + vendas registradas fora dela (EVO-RF-07)."""
        return self.reservas.count() + self.vendas_externas.count()

    def calcular_disponibilidade(self):
        return self.capacidade - self.vagas_ocupadas()

    def possui_vaga(self):
        return self.calcular_disponibilidade() > 0

    def pode_publicar(self):
        try:
            self.full_clean()
        except ValidationError:
            return False
        return self.status == StatusExcursao.RASCUNHO and self.pontos_embarque.exists()

    def __str__(self):
        return self.titulo


class ModeloOnibus(models.Model):
    """EVO-RF-04: cadastro de tipos de ônibus da agência (ex.: 46, 42, DD)."""

    agencia = models.ForeignKey(Agencia, on_delete=models.CASCADE, related_name="modelos_onibus")
    nome = models.CharField("nome do modelo", max_length=80)
    poltronas_andar_1 = models.PositiveSmallIntegerField(
        "poltronas no andar inferior (ou único)",
        help_text="Ônibus comum: todas as poltronas ficam aqui.",
    )
    poltronas_andar_2 = models.PositiveSmallIntegerField(
        "poltronas no andar superior", default=0,
        help_text="Só para ônibus de dois andares (DD). Deixe 0 no ônibus comum.",
    )

    LIMITE = 80

    class Meta:
        db_table = "sire_modelo_onibus"
        ordering = ("nome",)
        constraints = [
            models.UniqueConstraint(fields=("agencia", "nome"), name="modelo_onibus_unico"),
        ]

    @property
    def total(self):
        return (self.poltronas_andar_1 or 0) + (self.poltronas_andar_2 or 0)

    @property
    def dois_andares(self):
        return bool(self.poltronas_andar_2)

    def clean(self):
        if not self.poltronas_andar_1:
            raise ValidationError({"poltronas_andar_1": "Informe ao menos uma poltrona."})
        if self.total > self.LIMITE:
            raise ValidationError(f"O ônibus pode ter até {self.LIMITE} poltronas no total.")

    def __str__(self):
        andares = " · 2 andares" if self.dois_andares else ""
        return f"{self.nome} ({self.total} lugares{andares})"


class LocalEmbarque(models.Model):
    """EVO-RF-05: cadastro de locais de embarque da agência (o horário fica no pacote)."""

    agencia = models.ForeignKey(Agencia, on_delete=models.CASCADE, related_name="locais_embarque")
    nome = models.CharField("local", max_length=200)
    referencia = models.CharField("referência (opcional)", max_length=200, blank=True)

    class Meta:
        db_table = "sire_local_embarque"
        ordering = ("nome",)
        constraints = [
            models.UniqueConstraint(fields=("agencia", "nome"), name="local_embarque_unico"),
        ]

    def __str__(self):
        return self.nome


class PontoEmbarque(models.Model):
    local = models.CharField(max_length=200)
    horario = models.TimeField()
    excursao = models.ForeignKey(
        Excursao, on_delete=models.CASCADE, related_name="pontos_embarque"
    )

    class Meta:
        db_table = "sire_ponto_embarque"
        ordering = ("horario", "id")

    def __str__(self):
        return f"{self.local} — {self.horario:%H:%M}"


class Assento(models.Model):
    """Extensão EVO-RF-04: poltrona numerada do ônibus de uma excursão.

    Opcional: excursão sem mapa continua com a reserva por vaga (baseline).
    Com mapa, cada reserva ocupa exatamente um assento, e o banco garante
    que o mesmo assento não fique em duas reservas (OneToOne em Reserva).
    """

    excursao = models.ForeignKey(
        Excursao, on_delete=models.CASCADE, related_name="assentos"
    )
    numero = models.PositiveSmallIntegerField("número da poltrona")
    andar = models.PositiveSmallIntegerField(default=1)

    class Meta:
        db_table = "sire_assento"
        ordering = ("numero",)
        constraints = [
            models.UniqueConstraint(
                fields=("excursao", "numero"), name="assento_unico_por_excursao"
            ),
            models.CheckConstraint(
                condition=models.Q(numero__gt=0), name="assento_numero_positivo"
            ),
        ]

    @property
    def ocupado(self):
        return hasattr(self, "reserva") or hasattr(self, "venda_externa")

    def __str__(self):
        return f"Poltrona {self.numero:02d}"


class Reserva(models.Model):
    data_reserva = models.DateTimeField(auto_now_add=True)
    passageiro = models.ForeignKey(
        User, on_delete=models.PROTECT, related_name="reservas_sire"
    )
    excursao = models.ForeignKey(
        Excursao, on_delete=models.PROTECT, related_name="reservas"
    )
    ponto_embarque = models.ForeignKey(PontoEmbarque, on_delete=models.PROTECT)
    # EVO-RF-04: nulo nas excursões sem mapa; único (OneToOne) = assento travado.
    assento = models.OneToOneField(
        Assento, on_delete=models.PROTECT, null=True, blank=True, related_name="reserva"
    )

    # EVO-RF-08: dados de quem viaja nesta vaga. Uma conta pode reservar várias
    # vagas (para acompanhantes), mas a mesma pessoa não ocupa duas vagas da
    # mesma excursão. Em branco só nas reservas anteriores a esta extensão.
    nome_viajante = models.CharField("nome completo do viajante", max_length=150, blank=True)
    nascimento_viajante = models.DateField("data de nascimento", null=True, blank=True)
    telefone_viajante = models.CharField("telefone (WhatsApp)", max_length=20, blank=True)
    # EVO-RF-08 revisado: o titular (primeira vaga da conta = quem compra) informa
    # RG com órgão emissor E CPF; acompanhante, RG com órgão emissor OU CPF.
    titular = models.BooleanField("comprador (titular da conta)", default=False)
    rg_numero = models.CharField("RG", max_length=20, blank=True)
    rg_orgao = models.CharField("órgão emissor do RG", max_length=20, blank=True)
    cpf = models.CharField("CPF", max_length=11, blank=True)

    class Meta:
        db_table = "sire_reserva"
        ordering = ("-data_reserva", "-id")
        constraints = [
            models.UniqueConstraint(
                fields=("excursao", "rg_numero"), condition=~models.Q(rg_numero=""),
                name="reserva_rg_unico_por_excursao",
            ),
            models.UniqueConstraint(
                fields=("excursao", "cpf"), condition=~models.Q(cpf=""),
                name="reserva_cpf_unico_por_excursao",
            ),
            models.UniqueConstraint(
                fields=("excursao", "passageiro"), condition=models.Q(titular=True),
                name="um_titular_por_conta_e_excursao",
            ),
        ]

    @property
    def cpf_mascarado(self):
        return mascarar_cpf(self.cpf)

    @property
    def rg_mascarado(self):
        return mascarar_rg(self.rg_numero)

    @property
    def dados_incompletos(self):
        """Falta algo para a lista ANTT/ARTESP (reservas antigas, por exemplo)."""
        return not (
            self.nome_viajante and self.nascimento_viajante
            and not validar_documentos(self.rg_numero, self.rg_orgao, self.cpf, self.titular)
        )

    @property
    def nome_exibicao(self):
        return self.nome_viajante or self.passageiro.get_full_name() or self.passageiro.username

    def clean(self):
        perfil = (
            getattr(self.passageiro, "perfil", None) if self.passageiro_id else None
        )
        if not perfil or perfil.tipo != TipoPerfil.PASSAGEIRO:
            raise ValidationError("Reserva exige perfil Passageiro.")
        if (
            self.ponto_embarque_id
            and self.ponto_embarque.excursao_id != self.excursao_id
        ):
            raise ValidationError(
                {"ponto_embarque": "Escolha um embarque desta excursão."}
            )
        if self.excursao_id and self.excursao.status != StatusExcursao.PUBLICADA:
            raise ValidationError("A excursão não está publicada.")
        if not self.pk and self.excursao_id and not self.excursao.possui_vaga():
            raise ValidationError("Não há vagas disponíveis.")
        if self.excursao_id and self.excursao.assentos.exists():
            if not self.assento_id:
                raise ValidationError({"assento": "Escolha um assento no mapa do ônibus."})
            if self.assento.excursao_id != self.excursao_id:
                raise ValidationError({"assento": "Escolha um assento desta excursão."})
            ocupado = Reserva.objects.filter(assento_id=self.assento_id).exclude(pk=self.pk)
            if ocupado.exists() or VendaExterna.objects.filter(assento_id=self.assento_id).exists():
                raise ValidationError(
                    {"assento": f"A {self.assento} acabou de ser reservada. Escolha outra."}
                )
        elif self.assento_id:
            raise ValidationError({"assento": "Esta excursão não tem mapa de assentos."})
        self.rg_numero = normalizar_rg(self.rg_numero)
        self.rg_orgao = normalizar_orgao(self.rg_orgao)
        self.cpf = somente_digitos(self.cpf)
        if self.nome_viajante:  # reservas anteriores à EVO-RF-08 não têm viajante
            erros = validar_documentos(self.rg_numero, self.rg_orgao, self.cpf, self.titular)
            if erros:
                raise ValidationError(erros)
        if documento_ja_usado(self.excursao_id, self.rg_numero, self.cpf, reserva_id=self.pk):
            raise ValidationError(
                "Esta pessoa já tem uma vaga nesta excursão. Para reservar outra vaga, "
                "informe os dados de outro viajante."
            )

    def __str__(self):
        return f"Reserva {self.pk} — {self.excursao}"


class VendaExterna(models.Model):
    """EVO-RF-07: vaga vendida fora da plataforma (balcão, WhatsApp, parceiro).

    Ocupa uma vaga e, se houver mapa, trava uma poltrona — como um bloqueio de
    calendário. Guarda só o necessário para a lista de passageiros (minimização).
    """

    excursao = models.ForeignKey(Excursao, on_delete=models.CASCADE, related_name="vendas_externas")
    nome_passageiro = models.CharField("nome do passageiro", max_length=120)
    observacao = models.CharField(
        "canal ou observação (opcional)", max_length=200, blank=True,
        help_text="Ex.: venda no balcão, WhatsApp, parceiro. Não informe dados de pagamento.",
    )
    # EVO-RF-10: necessários para a lista ANTT/ARTESP. Opcionais no registro;
    # sem eles o passageiro fica "pendente" na lista oficial.
    nascimento = models.DateField("data de nascimento", null=True, blank=True)
    rg_numero = models.CharField("RG", max_length=20, blank=True)
    rg_orgao = models.CharField("órgão emissor do RG", max_length=20, blank=True)
    cpf = models.CharField("CPF", max_length=11, blank=True)
    ponto_embarque = models.ForeignKey(
        PontoEmbarque, on_delete=models.PROTECT, null=True, blank=True, verbose_name="embarque"
    )
    assento = models.OneToOneField(
        Assento, on_delete=models.PROTECT, null=True, blank=True, related_name="venda_externa"
    )
    registrada_por = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    registrada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "sire_venda_externa"
        ordering = ("-registrada_em", "-id")

    def clean(self):
        if self.ponto_embarque_id and self.ponto_embarque.excursao_id != self.excursao_id:
            raise ValidationError({"ponto_embarque": "Escolha um embarque desta excursão."})
        if not self.pk and self.excursao_id and not self.excursao.possui_vaga():
            raise ValidationError("Não há vagas disponíveis.")
        if self.excursao_id and self.excursao.assentos.exists():
            if not self.assento_id:
                raise ValidationError({"assento": "Escolha a poltrona vendida."})
            if self.assento.excursao_id != self.excursao_id:
                raise ValidationError({"assento": "Escolha uma poltrona desta excursão."})
            if (
                Reserva.objects.filter(assento_id=self.assento_id).exists()
                or VendaExterna.objects.filter(assento_id=self.assento_id).exclude(pk=self.pk).exists()
            ):
                raise ValidationError({"assento": f"A {self.assento} já está ocupada."})
        elif self.assento_id:
            raise ValidationError({"assento": "Esta excursão não tem mapa de assentos."})
        self.rg_numero = normalizar_rg(self.rg_numero)
        self.rg_orgao = normalizar_orgao(self.rg_orgao)
        self.cpf = somente_digitos(self.cpf)
        if self.rg_numero or self.cpf:
            erros = validar_documentos(self.rg_numero, self.rg_orgao, self.cpf, False)
            if erros:
                raise ValidationError(erros)
        if documento_ja_usado(self.excursao_id, self.rg_numero, self.cpf, venda_id=self.pk):
            raise ValidationError("Esta pessoa já tem uma vaga nesta excursão.")

    def __str__(self):
        return f"Venda externa — {self.nome_passageiro}"


class FotoExcursao(models.Model):
    """Extensão CAT-RF-03: o arquivo fica no Google Drive, não no PostgreSQL."""

    excursao = models.ForeignKey(
        Excursao, on_delete=models.CASCADE, related_name="fotos"
    )
    drive_id = models.CharField("ID no Google Drive", max_length=128, unique=True)
    criada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "sire_foto_excursao"
        ordering = ("id",)

    def __str__(self):
        return f"Foto {self.pk} — {self.excursao}"


class Favorito(models.Model):
    """EVO-RF-09: lista de desejos do passageiro (coração no catálogo)."""

    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name="favoritos")
    excursao = models.ForeignKey(Excursao, on_delete=models.CASCADE, related_name="favoritada_por")
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "sire_favorito"
        ordering = ("-criado_em", "-id")
        constraints = [
            models.UniqueConstraint(fields=("usuario", "excursao"), name="favorito_unico")
        ]

    def __str__(self):
        return f"{self.usuario} ♥ {self.excursao}"


class OrgaoRegulador(models.TextChoices):
    ANTT = "ANTT", "ANTT (viagem interestadual)"
    ARTESP = "ARTESP", "ARTESP (viagem intermunicipal em SP)"


class ComprovacaoViagem(ArquivoPrivado):
    """EVO-RF-10: licença/comunicado da viagem obtido pela agência com a lista do SIRE.

    Guarda a assinatura da lista no momento do envio; se a lista mudar depois,
    a comprovação fica desatualizada e precisa ser reenviada.
    """

    excursao = models.OneToOneField(Excursao, on_delete=models.CASCADE, related_name="comprovacao")
    orgao = models.CharField("órgão", max_length=6, choices=OrgaoRegulador.choices)
    numero = models.CharField("nº da licença de viagem ou protocolo do comunicado", max_length=60)
    assinatura_lista = models.CharField(max_length=64)
    passageiros_na_lista = models.PositiveIntegerField()
    enviada_em = models.DateTimeField(auto_now=True)
    enviada_por = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="+")

    class Meta:
        db_table = "sire_comprovacao_viagem"

    def __str__(self):
        return f"{self.get_orgao_display()} {self.numero} — {self.excursao}"

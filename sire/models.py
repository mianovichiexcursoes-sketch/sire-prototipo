"""Entidades da baseline ER-SIRE 2.1 e suas extensões. Usuário: User do Django."""

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models


class Agencia(models.Model):
    nome = models.CharField(max_length=150)

    class Meta:
        db_table = "sire_agencia"

    def __str__(self):
        return self.nome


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


class TipoDocumento(models.TextChoices):
    RG = "RG", "RG"
    CPF = "CPF", "CPF"


def somente_digitos(valor):
    return "".join(c for c in (valor or "") if c.isdigit())


def normalizar_documento(tipo, numero):
    """CPF: só dígitos. RG: dígitos e a letra X final (dígito verificador de alguns estados)."""
    numero = (numero or "").strip().upper()
    if tipo == TipoDocumento.CPF:
        return somente_digitos(numero)
    return "".join(c for c in numero if c.isdigit() or c == "X")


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


def mascarar_documento(tipo, numero):
    """Mostra só o fim do documento (privacidade): CPF ***.***.789-01, RG ****5678."""
    if not numero:
        return ""
    if tipo == TipoDocumento.CPF and len(numero) == 11:
        return f"***.***.{numero[6:9]}-{numero[9:]}"
    return "*" * max(len(numero) - 4, 0) + numero[-4:]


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


class StatusReserva(models.TextChoices):
    PENDENTE = "PENDENTE", "Aguardando aprovação"
    CONFIRMADA = "CONFIRMADA", "Confirmada"
    RECUSADA = "RECUSADA", "Recusada"
    CANCELADA = "CANCELADA", "Cancelada"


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

    def reservas_ativas(self):
        return self.reservas.filter(status__in=(StatusReserva.PENDENTE, StatusReserva.CONFIRMADA))

    def vagas_ocupadas(self):
        """Reservas da plataforma + vendas registradas fora dela (EVO-RF-07)."""
        return self.reservas_ativas().count() + self.vendas_externas.count()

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
    status = models.CharField(max_length=12, choices=StatusReserva.choices, default=StatusReserva.CONFIRMADA)
    motivo_decisao = models.CharField(max_length=500, blank=True, default="")
    assento_liberado = models.PositiveSmallIntegerField(null=True, blank=True)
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
    documento_tipo = models.CharField(
        "documento", max_length=3, choices=TipoDocumento.choices, blank=True
    )
    documento_numero = models.CharField("número do documento", max_length=20, blank=True)
    telefone_viajante = models.CharField("telefone (WhatsApp)", max_length=20, blank=True)

    class Meta:
        db_table = "sire_reserva"
        ordering = ("-data_reserva", "-id")
        constraints = [
            models.UniqueConstraint(
                fields=("excursao", "documento_tipo", "documento_numero"),
                condition=~models.Q(documento_numero="") & models.Q(status__in=["PENDENTE", "CONFIRMADA"]),
                name="viajante_unico_por_excursao",
            ),
            models.CheckConstraint(condition=models.Q(status__in=["PENDENTE","CONFIRMADA","RECUSADA","CANCELADA"]), name="reserva_status_valido"),
            models.CheckConstraint(condition=models.Q(status__in=["PENDENTE","CONFIRMADA"]) | models.Q(assento__isnull=True), name="reserva_inativa_sem_assento"),
        ]

    def liberar_assento(self):
        if self.assento_id:
            self.assento_liberado = self.assento.numero
            self.assento = None

    @property
    def documento_mascarado(self):
        return mascarar_documento(self.documento_tipo, self.documento_numero)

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
        if self.documento_numero:
            self.documento_numero = normalizar_documento(self.documento_tipo, self.documento_numero)
            if self.documento_tipo == TipoDocumento.CPF and not cpf_valido(self.documento_numero):
                raise ValidationError({"documento_numero": "CPF inválido. Confira os números."})
            if self.documento_tipo == TipoDocumento.RG and not 5 <= len(self.documento_numero) <= 14:
                raise ValidationError({"documento_numero": "RG inválido. Confira os números."})
            repetido = Reserva.objects.filter(
                status__in=(StatusReserva.PENDENTE, StatusReserva.CONFIRMADA),
                excursao_id=self.excursao_id,
                documento_tipo=self.documento_tipo,
                documento_numero=self.documento_numero,
            ).exclude(pk=self.pk)
            if repetido.exists():
                raise ValidationError(
                    "Esta pessoa já tem uma vaga nesta excursão. Para reservar outra vaga, "
                    "informe os dados de outro viajante."
                )

    def __str__(self):
        return f"Reserva {self.pk} — {self.excursao}"


class SolicitacaoReserva(models.Model):
    class Tipo(models.TextChoices):
        CANCELAMENTO = "CANCELAMENTO", "Cancelamento"
        ALTERACAO = "ALTERACAO", "Alteração de embarque"

    class Estado(models.TextChoices):
        PENDENTE = "PENDENTE", "Em análise"
        ACEITA = "ACEITA", "Aceita"
        RECUSADA = "RECUSADA", "Recusada"
        RETIRADA = "RETIRADA", "Retirada pelo passageiro"

    reserva = models.ForeignKey(Reserva, on_delete=models.PROTECT, related_name="solicitacoes")
    tipo = models.CharField(max_length=12, choices=Tipo.choices)
    estado = models.CharField(max_length=10, choices=Estado.choices, default=Estado.PENDENTE)
    motivo = models.CharField(max_length=500)
    novo_embarque = models.ForeignKey(PontoEmbarque, null=True, blank=True, on_delete=models.PROTECT)
    resposta = models.CharField(max_length=500, blank=True, default="")
    criada_em = models.DateTimeField(auto_now_add=True)
    decidida_em = models.DateTimeField(null=True, blank=True)
    decidida_por = models.ForeignKey(User, null=True, blank=True, on_delete=models.PROTECT, related_name="decisoes_sire")

    class Meta:
        db_table = "sire_solicitacao_reserva"
        ordering = ("-criada_em", "-id")
        constraints = [
            models.UniqueConstraint(fields=("reserva",), condition=models.Q(estado="PENDENTE"), name="uma_solicitacao_pendente"),
        ]


class VendaExterna(models.Model):
    """EVO-RF-07: vaga vendida fora da plataforma (balcão, WhatsApp, parceiro).

    Ocupa uma vaga e, se houver mapa, trava uma poltrona — como um bloqueio de
    calendário. Guarda só o necessário para a lista de passageiros (minimização).
    """

    excursao = models.ForeignKey(Excursao, on_delete=models.CASCADE, related_name="vendas_externas")
    nome_passageiro = models.CharField("nome do passageiro", max_length=120)
    observacao = models.CharField(
        "canal ou observação (opcional)", max_length=200, blank=True,
        help_text="Ex.: venda no balcão, WhatsApp, parceiro. Não informe CPF nem pagamento.",
    )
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

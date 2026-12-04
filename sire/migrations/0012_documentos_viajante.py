"""EVO-RF-08 revisado e EVO-RF-10: RG + órgão emissor e CPF separados; titular.

Migra os dados da 0011 (documento_tipo/documento_numero) para os novos campos
antes de remover as colunas antigas. A primeira reserva de cada conta em cada
excursão passa a ser a do titular.
"""

from django.db import migrations, models


def migrar_documentos(apps, schema_editor):
    Reserva = apps.get_model("sire", "Reserva")
    vistos = set()
    for reserva in Reserva.objects.order_by("data_reserva", "id"):
        if reserva.documento_tipo == "CPF":
            reserva.cpf = reserva.documento_numero
        elif reserva.documento_tipo == "RG":
            reserva.rg_numero = reserva.documento_numero
        chave = (reserva.excursao_id, reserva.passageiro_id)
        reserva.titular = chave not in vistos
        vistos.add(chave)
        reserva.save(update_fields=["cpf", "rg_numero", "titular"])


def voltar_documentos(apps, schema_editor):
    Reserva = apps.get_model("sire", "Reserva")
    for reserva in Reserva.objects.all():
        if reserva.rg_numero:
            reserva.documento_tipo, reserva.documento_numero = "RG", reserva.rg_numero
        elif reserva.cpf:
            reserva.documento_tipo, reserva.documento_numero = "CPF", reserva.cpf
        reserva.save(update_fields=["documento_tipo", "documento_numero"])


class Migration(migrations.Migration):
    dependencies = [("sire", "0011_viajantes_favoritos")]

    operations = [
        migrations.AddField(
            model_name="reserva", name="titular",
            field=models.BooleanField(default=False, verbose_name="comprador (titular da conta)"),
        ),
        migrations.AddField(
            model_name="reserva", name="rg_numero",
            field=models.CharField(blank=True, max_length=20, verbose_name="RG"),
        ),
        migrations.AddField(
            model_name="reserva", name="rg_orgao",
            field=models.CharField(blank=True, max_length=20, verbose_name="órgão emissor do RG"),
        ),
        migrations.AddField(
            model_name="reserva", name="cpf",
            field=models.CharField(blank=True, max_length=11, verbose_name="CPF"),
        ),
        migrations.RunPython(migrar_documentos, voltar_documentos),
        migrations.RemoveConstraint(model_name="reserva", name="viajante_unico_por_excursao"),
        migrations.RemoveField(model_name="reserva", name="documento_tipo"),
        migrations.RemoveField(model_name="reserva", name="documento_numero"),
        migrations.AddConstraint(
            model_name="reserva",
            constraint=models.UniqueConstraint(
                condition=~models.Q(rg_numero=""), fields=("excursao", "rg_numero"),
                name="reserva_rg_unico_por_excursao",
            ),
        ),
        migrations.AddConstraint(
            model_name="reserva",
            constraint=models.UniqueConstraint(
                condition=~models.Q(cpf=""), fields=("excursao", "cpf"),
                name="reserva_cpf_unico_por_excursao",
            ),
        ),
        migrations.AddConstraint(
            model_name="reserva",
            constraint=models.UniqueConstraint(
                condition=models.Q(titular=True), fields=("excursao", "passageiro"),
                name="um_titular_por_conta_e_excursao",
            ),
        ),
        migrations.AddField(
            model_name="vendaexterna", name="nascimento",
            field=models.DateField(blank=True, null=True, verbose_name="data de nascimento"),
        ),
        migrations.AddField(
            model_name="vendaexterna", name="rg_numero",
            field=models.CharField(blank=True, max_length=20, verbose_name="RG"),
        ),
        migrations.AddField(
            model_name="vendaexterna", name="rg_orgao",
            field=models.CharField(blank=True, max_length=20, verbose_name="órgão emissor do RG"),
        ),
        migrations.AddField(
            model_name="vendaexterna", name="cpf",
            field=models.CharField(blank=True, max_length=11, verbose_name="CPF"),
        ),
        migrations.AlterField(
            model_name="vendaexterna", name="observacao",
            field=models.CharField(
                blank=True, max_length=200, verbose_name="canal ou observação (opcional)",
                help_text="Ex.: venda no balcão, WhatsApp, parceiro. Não informe dados de pagamento.",
            ),
        ),
    ]

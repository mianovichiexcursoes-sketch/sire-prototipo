from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("sire", "0011_viajantes_favoritos"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]
    operations = [
        migrations.RemoveConstraint(model_name="reserva", name="viajante_unico_por_excursao"),
        migrations.AddField(model_name="reserva", name="status", field=models.CharField(max_length=12, choices=[("PENDENTE","Aguardando aprovação"),("CONFIRMADA","Confirmada"),("RECUSADA","Recusada"),("CANCELADA","Cancelada")], default="CONFIRMADA")),
        migrations.AddField(model_name="reserva", name="motivo_decisao", field=models.CharField(max_length=500, blank=True, default="")),
        migrations.AddField(model_name="reserva", name="assento_liberado", field=models.PositiveSmallIntegerField(null=True, blank=True)),
        migrations.AddConstraint(model_name="reserva", constraint=models.CheckConstraint(condition=models.Q(status__in=["PENDENTE","CONFIRMADA","RECUSADA","CANCELADA"]), name="reserva_status_valido")),
        migrations.AddConstraint(model_name="reserva", constraint=models.CheckConstraint(condition=models.Q(status__in=["PENDENTE","CONFIRMADA"]) | models.Q(assento__isnull=True), name="reserva_inativa_sem_assento")),
        migrations.AddConstraint(model_name="reserva", constraint=models.UniqueConstraint(fields=("excursao","documento_tipo","documento_numero"), condition=~models.Q(documento_numero="") & models.Q(status__in=["PENDENTE","CONFIRMADA"]), name="viajante_unico_por_excursao")),
        migrations.CreateModel(name="SolicitacaoReserva", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("tipo", models.CharField(max_length=12, choices=[("CANCELAMENTO","Cancelamento"),("ALTERACAO","Alteração de embarque")])),
            ("estado", models.CharField(max_length=10, choices=[("PENDENTE","Em análise"),("ACEITA","Aceita"),("RECUSADA","Recusada"),("RETIRADA","Retirada pelo passageiro")], default="PENDENTE")),
            ("motivo", models.CharField(max_length=500)),
            ("resposta", models.CharField(max_length=500, blank=True, default="")),
            ("criada_em", models.DateTimeField(auto_now_add=True)),
            ("decidida_em", models.DateTimeField(null=True, blank=True)),
            ("reserva", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="solicitacoes", to="sire.reserva")),
            ("novo_embarque", models.ForeignKey(null=True, blank=True, on_delete=django.db.models.deletion.PROTECT, to="sire.pontoembarque")),
            ("decidida_por", models.ForeignKey(null=True, blank=True, on_delete=django.db.models.deletion.PROTECT, related_name="decisoes_sire", to=settings.AUTH_USER_MODEL)),
        ], options={"db_table":"sire_solicitacao_reserva","ordering":("-criada_em","-id")}),
        migrations.AddConstraint(model_name="solicitacaoreserva", constraint=models.UniqueConstraint(fields=("reserva",), condition=models.Q(estado="PENDENTE"), name="uma_solicitacao_pendente")),
    ]

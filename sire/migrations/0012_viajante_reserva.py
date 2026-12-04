from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [("sire", "0011_fluxo_reservas")]
    operations = [
        migrations.AddField(model_name="reserva", name="viajante_nome", field=models.CharField(max_length=200, blank=True, default="")),
        migrations.AddField(model_name="reserva", name="viajante_nascimento", field=models.DateField(null=True, blank=True)),
    ]

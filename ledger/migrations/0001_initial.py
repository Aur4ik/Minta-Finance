from decimal import Decimal
from django.db import migrations, models
from django.core.validators import MinValueValidator
from django.utils.timezone import localdate


class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency('auth.User')]
    operations = [
        migrations.CreateModel(
            name='Category',
            fields=[
                ('id',models.BigAutoField(primary_key=True, auto_created=True, serialize=False, verbose_name='ID')),
                ('name',models.CharField('Категория', max_length=60, unique=True)),
            ],
            options={'verbose_name':'категория','verbose_name_plural':'Категории'}),
        migrations.CreateModel(
            name='Entry',
            fields=[
                ('id',models.BigAutoField(primary_key=True, auto_created=True, serialize=False, verbose_name='ID')),
                ('title',models.CharField('Название', max_length=100)),
                ('kind',models.CharField('Тип', max_length=3, choices=[('out','Расход'),('in','Доход')])),
                ('amount',models.DecimalField('Сумма, ₸', max_digits=12, decimal_places=2,
                                               validators=[MinValueValidator(Decimal('0.01'))])),
                ('date',models.DateField('Дата', default=localdate)),
                ('category',models.ForeignKey('ledger.category', on_delete=models.PROTECT, verbose_name='Категория')),
                ('owner',models.ForeignKey('auth.user', on_delete=models.CASCADE)),
            ],
            options={'verbose_name':'операция','verbose_name_plural':'Операции','ordering':['-date','-pk']}),
    ]

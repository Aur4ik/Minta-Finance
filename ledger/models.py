from django.db import models
from django.contrib.auth.models import User
from django.utils.timezone import localdate
from decimal import Decimal
from django.core.validators import MinValueValidator


class Category(models.Model):
    name = models.CharField('Категория', max_length=60, unique=True)

    class Meta:
        verbose_name = 'категория'
        verbose_name_plural = 'Категории'

    def __str__(self):
        return self.name


class Entry(models.Model):
    TYPES = [('out','Расход'), ('in','Доход')]
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, verbose_name='Категория')
    title = models.CharField('Название', max_length=100)
    kind = models.CharField('Тип', max_length=3, choices=TYPES)
    amount = models.DecimalField('Сумма, ₸', max_digits=12, decimal_places=2,
                                 validators=[MinValueValidator(Decimal('0.01'))])
    date = models.DateField('Дата', default=localdate)

    class Meta:
        verbose_name = 'операция'
        verbose_name_plural = 'Операции'
        ordering = ['-date','-pk']

    def __str__(self):
        return self.title



class Budget(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    month = models.DateField()
    amount = models.DecimalField(max_digits=12, decimal_places=2,
                                 validators=[MinValueValidator(Decimal('0.01'))])

    class Meta:
        unique_together = ('owner', 'category', 'month')

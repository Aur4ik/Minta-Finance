from datetime import timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.db import transaction
from django.utils.timezone import localdate
from ledger.models import Category, Entry, Budget


class Command(BaseCommand):
    @transaction.atomic
    def handle(self, **options):
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin','admin@example.com','MintaAdmin!47')
        examples = [
            ('Кофе в парке','Еда',1200,0),
            ('Каршеринг','Транспорт',2300,1),
            ('Съёмка портретов','Фриланс',-45000,2),
            ('Кофе и завтрак','Еда',3500,3),
            ('Йога','Спорт',18000,5),
            ('Продукты','Еда',15000,7),
            ('Зарплата','Работа',-300000,12),
            ('Аренда квартиры','Дом',110000,14),
            ('Концерт','Досуг',5000,34),
        ]
        for name, factor in [('mira',1),('timur',2)]:
            if User.objects.filter(username=name).exists():
                continue
            user = User.objects.create_user(name, name+'@example.com','DemoMinta!47')
            for title, category, amount, days in examples:
                group, _ = Category.objects.get_or_create(name=category)
                Entry.objects.create(owner=user, title=title, category=group,
                                     amount=abs(amount)*factor, kind='in' if amount < 0 else 'out',
                                     date=localdate()-timedelta(days=days))


            for label, amount in [('Еда', 30000), ('Транспорт', 15000), ('Спорт', 16000)]:
                Budget.objects.create(owner=user, month=localdate().replace(day=1),
                                      category=Category.objects.get(name=label), amount=amount*factor)

from django.test import TestCase, Client
from django.core.management import call_command
from django.contrib.auth.models import User
from .models import Entry, Category


class MintaTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed')
        cls.user = User.objects.get(username='mira')

    def setUp(self):
        self.client.force_login(self.user)

    def test_pages(self):
        for path in ['/', '/profile/', '/new/', '/entries/', '/stats/', '/login/', '/register/']:
            self.assertEqual(self.client.get(path).status_code, 200)
        self.client.force_login(User.objects.get(username='admin'))
        for path in ['/admin/', '/admin/ledger/entry/', '/admin/ledger/category/']:
            self.assertEqual(self.client.get(path).status_code, 200)

    def test_stats(self):
        result = self.client.get('/stats/').context
        self.assertEqual(result['income'], 345000)
        self.assertEqual(result['spent'], 155000)
        self.assertEqual(result['count'], 9)
        self.assertEqual(result['groups'].get(category__name='Еда')['total'], 19700)
        rows = self.client.get('/entries/', {'q':'Коф','kind':'out','sort':'amount'}).context['rows']
        self.assertEqual([r.amount for r in rows], [1200,3500])

    def test_private(self):
        other = Entry.objects.filter(owner__username='timur').first()
        for suffix in ['', 'edit/', 'delete/']:
            path = f'/entries/{other.pk}/' + suffix
            self.assertEqual(self.client.get(path).status_code,404)
            # DetailView rejects POST before looking up the entry.
            expected = 405 if suffix == '' else 404
            self.assertEqual(self.client.post(path).status_code, expected, path)
            self.assertEqual(Client().get(path).status_code,302)

    def test_crud(self):
        data = dict(title='Тест', category=Category.objects.first().pk, kind='out', date='2026-01-01', amount=-1)
        self.assertContains(self.client.post('/new/',data),'больше нуля')
        data['amount'] = '0.01'
        self.client.post('/new/',data)
        entry = Entry.objects.get(owner=self.user,title='Тест')
        path = f'/entries/{entry.pk}/'
        self.assertContains(self.client.get(path),'Тест')
        data['amount'] = 400
        self.client.post(path+'edit/',data)
        entry.refresh_from_db()
        self.assertEqual(entry.amount,400)
        self.assertContains(self.client.get(path+'delete/'),'Удалить')
        self.client.post(path+'delete/')
        self.assertFalse(Entry.objects.filter(pk=entry.pk).exists())

    def test_auth(self):
        self.client.post('/logout/')
        self.assertEqual(self.client.get('/profile/').status_code,302)
        self.client.post('/register/',dict(username='newbie',password1='DemoMinta!47',password2='DemoMinta!47'))
        self.assertContains(self.client.get('/profile/'),'newbie')
        self.client.post('/logout/')
        self.client.post('/login/',dict(username='mira',password='DemoMinta!47'))
        self.assertContains(self.client.get('/profile/'),'mira')

    def test_plan(self):
        from .models import Budget
        path = '/?month=2026-01'
        category = Category.objects.create(name='Тестовый обед')
        Entry.objects.create(owner=self.user, category=category, title='Обед',
                             date='2026-01-12', kind='out', amount=900)
        def save(amount):
            return self.client.post(path, dict(category=category.pk, amount=amount), follow=True)
        self.assertContains(save(700), 'Превышение на 200')
        self.assertFalse(any(p['cap'] and p['name']==category.name for p in self.client.get('/?month=2026-02').context['plans']))
        self.assertNotContains(save(1000), 'Превышение')
        self.assertEqual(Budget.objects.filter(category=category).count(), 1)
        self.client.force_login(User.objects.get(username='timur'))
        self.assertFalse(any(p['cap'] and p['name']==category.name for p in self.client.get(path).context['plans']))
        self.client.force_login(self.user)
        save(0)
        self.assertFalse(Budget.objects.filter(category=category).exists())

    def test_landing(self):
        self.assertContains(Client().get('/'), 'Составить план')


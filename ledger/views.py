from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Sum, Count, Avg, Max, Q
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import DetailView
from .forms import EntryForm, Filters
from .models import Entry


from datetime import datetime, timedelta
from calendar import monthrange
from django.utils.timezone import localdate
from django import forms
from .models import Category, Budget


class PlanForm(forms.Form):
    category = forms.ModelChoiceField(Category.objects.order_by('name'), label='Категория')
    amount = forms.DecimalField(label='Лимит, ₸', min_value=0, max_digits=12, decimal_places=2)


def home(request):
    if not request.user.is_authenticated:
        return render(request, 'welcome.html')
    try:
        month = datetime.strptime(request.GET.get('month', ''), '%Y-%m').date()
        if not 1900 <= month.year <= 2100:
            raise ValueError
    except ValueError:
        month = localdate().replace(day=1)
    last = month.replace(day=monthrange(month.year, month.month)[1])
    budgets = Budget.objects.filter(owner=request.user, month=month)
    form = PlanForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        category, amount = form.cleaned_data['category'], form.cleaned_data['amount']
        if amount:
            Budget.objects.update_or_create(owner=request.user, month=month, category=category,
                                            defaults={'amount': amount})
        else:
            budgets.filter(category=category).delete()
        return redirect('/?month=' + month.strftime('%Y-%m'))
    rows = mine(request).filter(date__range=(month, last))
    limits = {b.category.name: b.amount for b in budgets.select_related('category')}
    expenses = dict(rows.filter(kind='out').order_by().values_list('category__name').annotate(Sum('amount')))
    plans = []
    for name in sorted(limits.keys() | expenses.keys()):
        spent, cap = expenses.get(name, 0), limits.get(name)
        plans.append(dict(name=name, spent=spent, cap=cap,
                          over=spent-cap if cap and spent > cap else 0,
                          pct=min(100, round(100*spent/cap)) if cap else 0))
    return render(request, 'dashboard.html', dict(
        month=month, prev=month-timedelta(days=1), next=last+timedelta(days=1),
        last=last, plans=plans, form=form, rows=rows[:4], **totals(rows)))

def mine(request):
    return Entry.objects.filter(owner=request.user).select_related('category')


def totals(rows):
    data = rows.aggregate(
        income=Sum('amount', filter=Q(kind='in'), default=0),
        spent=Sum('amount', filter=Q(kind='out'), default=0),
        average=Avg('amount', filter=Q(kind='out'), default=0),
        largest=Max('amount', filter=Q(kind='out'), default=0),
        count=Count('pk'))
    data['balance'] = data['income'] - data['spent']
    return data


def register(request):
    form = UserCreationForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.save())
        return redirect('home')
    return render(request, 'form.html', {'form':form, 'title':'Регистрация'})


@login_required
def profile(request):
    return render(request, 'profile.html', totals(mine(request)))


def filtered(request):
    form = Filters(request.GET)
    rows = mine(request)
    if not form.is_valid():
        return form, rows.none()
    data = form.cleaned_data
    for field, lookup in [('q','title__icontains'), ('kind','kind'), ('category','category'),
                          ('since','date__gte'), ('until','date__lte')]:
        if data[field]:
            rows = rows.filter(**{lookup:data[field]})
    return form, rows.order_by(data['sort'] or '-date', '-pk')


@login_required
def entries(request):
    form, rows = filtered(request)
    return render(request,'entries.html', {'form':form, 'rows':rows})


@login_required
def stats(request):
    form, rows = filtered(request)
    groups = rows.values('category__name','kind').annotate(
        total=Sum('amount'), number=Count('pk')).order_by('-total')
    return render(request,'stats.html', {'form':form, 'groups':groups, **totals(rows)})


class Detail(LoginRequiredMixin, DetailView):
    template_name = 'detail.html'

    def get_queryset(self):
        return mine(self.request)


@login_required
def edit(request, pk=None):
    entry = get_object_or_404(mine(request), pk=pk) if pk else Entry(owner=request.user)
    form = EntryForm(request.POST if request.method == 'POST' else None, instance=entry)
    if request.method == 'POST' and form.is_valid():
        return redirect('detail', pk=form.save().pk)
    return render(request,'form.html', {'form':form, 'title':'Редактирование' if pk else 'Новая операция'})


@login_required
def delete(request, pk):
    entry = get_object_or_404(mine(request), pk=pk)
    if request.method == 'POST':
        entry.delete()
        return redirect('entries')
    return render(request,'delete.html', {'object':entry})



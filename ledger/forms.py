from django import forms
from .models import Entry, Category


class EntryForm(forms.ModelForm):
    class Meta:
        model = Entry
        fields = ['title','kind','category','amount','date']
        widgets = {'date':forms.DateInput(format='%Y-%m-%d', attrs={'type':'date'})}

    def clean_amount(self):
        amount = self.cleaned_data['amount']
        if amount <= 0:
            raise forms.ValidationError('Введите сумму больше нуля.')
        return amount


class Filters(forms.Form):
    q = forms.CharField(label='Поиск', required=False, widget=forms.TextInput(attrs={'placeholder':'Название операции'}))
    kind = forms.ChoiceField(label='Тип', choices=[('','Все типы')] + Entry.TYPES, required=False)
    category = forms.ModelChoiceField(Category.objects.all(), label='Категория', empty_label='Все категории', required=False)
    sort = forms.ChoiceField(label='Сортировка', required=False, choices=[
        ('-date','Сначала новые'),('date','Сначала старые'),('-amount','Сначала крупные'),('amount','Сначала мелкие')])
    since = forms.DateField(label='С даты', required=False, widget=forms.DateInput(attrs={'type':'date'}))
    until = forms.DateField(label='По дату', required=False, widget=forms.DateInput(attrs={'type':'date'}))

    def clean(self):
        data = super().clean()
        if data.get('since') and data.get('until') and data['since'] > data['until']:
            raise forms.ValidationError('Начало периода позже окончания.')
        return data

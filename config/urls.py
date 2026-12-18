from django.contrib import admin
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path
from ledger import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('login/', LoginView.as_view(template_name='form.html', extra_context={'title':'Вход'}), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('register/', views.register, name='register'),
    path('profile/', views.profile, name='profile'),
    path('entries/', views.entries, name='entries'),
    path('stats/', views.stats, name='stats'),
    path('new/', views.edit, name='new'),
    path('entries/<int:pk>/', views.Detail.as_view(), name='detail'),
    path('entries/<int:pk>/edit/', views.edit, name='edit'),
    path('entries/<int:pk>/delete/', views.delete, name='delete'),
]

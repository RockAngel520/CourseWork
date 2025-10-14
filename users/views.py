import secrets

from django.contrib.auth.forms import PasswordResetForm
from django.contrib.auth.views import PasswordResetView
from django.core.mail import send_mail
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy, reverse
from django.views.generic import CreateView, UpdateView, DetailView, ListView

from users.forms import UserRegisterForm, UserUpdateForm
from users.models import User

from config.settings import EMAIL_HOST_USER


class UserListView(ListView):
    model = User
    template_name = 'users.html'

    def get_queryset(self):
        queryset = super().get_queryset()
        if (self.request.user.has_perm('users.view_user') or self.request.user.is_superuser):
            return queryset


class UserCreateView(CreateView):
    model = User
    template_name = 'register.html'
    form_class = UserRegisterForm
    success_url = reverse_lazy('users:login')

    def form_valid(self, form):
        user = form.save()
        user.is_active = False
        token = secrets.token_hex(16)
        user.token = token
        user.save()
        host = self.request.get_host()
        url = f'http://{host}/users/email_confirm/{token}/'

        send_mail(
            subject='Подтверждение почты',
            message=f'Привет, перейди по ссылке для подтверждения почты {url}.',
            from_email=EMAIL_HOST_USER,
            recipient_list=[user.email]
        )

        return super().form_valid(form)


class UserUpdateView(UpdateView):
    model = User
    template_name = 'update.html'
    form_class = UserUpdateForm

    def get_success_url(self):
        return reverse_lazy('users:profile', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        user = form.save()

        send_mail(
            subject='Информация обновлена',
            message="Спасибо, что актуализировали информацию в нашем сервисе!",
            from_email=EMAIL_HOST_USER,
            recipient_list=[user.email]
        )

        return super().form_valid(form)


def email_verification(token):
    user = get_object_or_404(User, token=token)
    user.is_active = True
    user.save()
    return redirect(reverse('users:login'))


class UserDetailView(DetailView):
    model = User
    template_name = 'profile.html'


class UserForgetPasswordView(PasswordResetView):
    template_name = 'password_reset.html'
    form_class = PasswordResetForm
    email_template_name = 'password_reset_email.html'
    subject_template_name = 'password_reset_subject.txt'
    success_url = reverse_lazy('users:password_reset_done')


def deactivate_users(request, pk):
    user = get_object_or_404(User, pk=pk)

    # Проверка прав (например, только для суперпользователей или менеджеров)
    if not (request.user.is_superuser or request.user.has_perm('users.view_user')):
        return HttpResponseRedirect(reverse('users:users'))

    user.is_active = False
    user.save()

    return HttpResponseRedirect(reverse('users:users'))

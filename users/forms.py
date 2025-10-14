from django.contrib.auth.forms import UserCreationForm, PasswordResetForm
from django.forms import forms

from service.forms import StyleFormMixin
from users.models import User
from django.contrib.auth.forms import PasswordResetForm
from django.contrib.auth import get_user_model


class UserRegisterForm(StyleFormMixin, UserCreationForm):
    class Meta:
        model = User
        fields = ('email', 'password1', 'password2')


class UserUpdateForm(StyleFormMixin, UserCreationForm):
    class Meta:
        model = User
        fields = ('email', 'phone', 'country', 'avatar', 'password1', 'password2')


class UserForgetPasswordForm(PasswordResetForm):
    def clean_email(self):
        email = self.cleaned_data['email']
        User = get_user_model()
        if not User.objects.filter(email__iexact=email, is_active=True).exists():
            raise forms.ValidationError("Пользователь с таким email не найден.")
        return email

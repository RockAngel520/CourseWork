from django.forms import BooleanField, ModelForm, DateTimeField

from service.models import MailingRecipient, Message, Newsletter


class StyleFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if isinstance(field, BooleanField):
                field.widget.attrs['class'] = "form-check-input"
            elif isinstance(field, DateTimeField):
                # Для DateTimeField добавляем специальные классы и атрибуты
                field.widget.attrs['class'] = "form-control datetimepicker"
                field.widget.attrs['placeholder'] = "ГГГГ-ММ-ДД ЧЧ:ММ:СС"
            else:
                field.widget.attrs['class'] = "form-control"


class MailingRecipientForm(StyleFormMixin, ModelForm):
    class Meta:
        model = MailingRecipient
        exclude = ("owner",)


class MessageForm(StyleFormMixin, ModelForm):
    class Meta:
        model = Message
        exclude = ("owner",)


class NewsletterForm(StyleFormMixin, ModelForm):
    class Meta:
        model = Newsletter
        exclude = ("owner",)

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request')
        user = self.request.user
        super().__init__(*args, **kwargs)
        self.fields['recipients'].queryset = MailingRecipient.objects.filter(owner=user)
        self.fields['message'].queryset = Message.objects.filter(owner=user)

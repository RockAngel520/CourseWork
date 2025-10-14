from django.core.mail import send_mail
from django.db import models

from config.settings import EMAIL_HOST_USER
from users.models import User


class MailingRecipient(models.Model):
    email = models.EmailField(unique=True, verbose_name='Email')
    name = models.CharField(max_length=300, verbose_name='ФИО', help_text="Введите ФИО")
    comment = models.TextField(verbose_name="Комментарий", help_text="Введите комментарий", blank=True, null=True)
    owner = models.ForeignKey(User, verbose_name="Владелец", blank=True, null=True, on_delete=models.SET_NULL)

    def __str__(self):
        return self.email

    class Meta:
        verbose_name = 'Получатель рассылки'
        verbose_name_plural = 'Получатели рассылки'
        ordering = ['email', 'name', 'comment']
        permissions = [
            ('can_moderate_recipients', 'Can moderate recipients'),
        ]


class Message(models.Model):
    title = models.CharField(max_length=300, verbose_name='Тема письма')
    body = models.TextField(verbose_name="Тело письма", help_text="Введите само письмо", blank=True, null=True)
    owner = models.ForeignKey(User, verbose_name="Владелец", blank=True, null=True, on_delete=models.SET_NULL)

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'Сообщение'
        verbose_name_plural = 'Сообщения'
        ordering = ['title']
        permissions = [
            ('can_moderate_messages', 'Can moderate messages'),
        ]


class Newsletter(models.Model):
    started_at = models.DateTimeField(verbose_name="Дата и время первой отправки")
    finished_at = models.DateTimeField(verbose_name="Дата и время окончания отправки")
    status = models.CharField(max_length=9, verbose_name='Статус')
    message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        related_name="newsletters",
        verbose_name="Сообщение",
        help_text="Выберите сообщение",
    )
    recipients = models.ManyToManyField(
        MailingRecipient,
        related_name="mailing_recipients",
        verbose_name="Получатели",
        help_text="Выберите получателей",
    )
    owner = models.ForeignKey(User, verbose_name="Владелец", blank=True, null=True, on_delete=models.SET_NULL)

    def __str__(self):
        return f'{self.message} {self.status}'

    def send_newsletter(self):
        recipients = self.recipients.all()
        for recipient in self.recipients.all():
            send_mail(
                subject=self.message.title,
                message=self.message.body,
                from_email=EMAIL_HOST_USER,
                recipient_list=[recipient.email]
            )

        return len(recipients)

    class Meta:
        verbose_name = 'Рассылка'
        verbose_name_plural = 'Рассылки'
        ordering = ['started_at', 'finished_at', 'status', 'message']
        permissions = [
            ('can_moderate_newsletters', 'Can moderate_newsletters'),
        ]


class AttemptedMailing(models.Model):
    attempted_at = models.DateTimeField(verbose_name="Дата и время попытки")
    status = models.CharField(max_length=10, verbose_name='Статус')
    mail_response = models.TextField(verbose_name="Ответ почтового сервера")
    newsletter = models.ForeignKey(
        Newsletter,
        on_delete=models.CASCADE,
        related_name="attempted_mailings",
        verbose_name="Рассылка",
        help_text="Выберите рассылку",
    )

    def __str__(self):
        return f'{self.newsletter} {self.status}'

    class Meta:
        verbose_name = 'Попытка рассылки'
        verbose_name_plural = 'Попытки рассылки'
        ordering = ['attempted_at', 'mail_response', 'status', 'newsletter']

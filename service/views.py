from datetime import datetime

from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.http import HttpResponseRedirect
from django.shortcuts import redirect, get_object_or_404
from django.urls import reverse_lazy, reverse
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView
from django.contrib import messages

from service.forms import MailingRecipientForm, MessageForm, NewsletterForm
from service.models import Newsletter, MailingRecipient, Message, AttemptedMailing
from service.services import HomeService, get_news_letters_from_cashe


class HomeTemplateView(TemplateView):
    template_name = 'home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        if user.is_authenticated:
            context['count_newsletters'] = HomeService.count_newsletters(user)
            context['count_active_newsletters'] = HomeService.count_active_newsletters(user)
            context['count_unique_recipients'] = HomeService.count_unique_recipients(user)

        return context


class MailingRecipientListView(LoginRequiredMixin, ListView):
    model = MailingRecipient
    template_name = 'mailing_recipients.html'

    def get_queryset(self):
        queryset = super().get_queryset()
        if (self.request.user.has_perm('service.can_moderate_recipients') or self.request.user.is_superuser):
            return queryset
        return queryset.filter(owner=self.request.user)


class MailingRecipientDetailView(LoginRequiredMixin, DetailView):
    model = MailingRecipient
    template_name = 'mailing_recipient.html'


class MailingRecipientCreateView(LoginRequiredMixin, CreateView):
    model = MailingRecipient
    template_name = 'mailing_recipient_create.html'
    form_class = MailingRecipientForm
    success_url = reverse_lazy('service:mailing_recipients')

    def form_valid(self, form):
        mailing_recipient = form.save()
        user = self.request.user
        mailing_recipient.owner = user
        mailing_recipient.save()
        return super().form_valid(form)


class MailingRecipientUpdateView(LoginRequiredMixin, UpdateView):
    model = MailingRecipient
    template_name = 'mailing_recipient_update.html'
    form_class = MailingRecipientForm
    success_url = reverse_lazy('service:mailing_recipients')

    def get_success_url(self):
        return reverse('service:mailing_recipient', args=[self.kwargs.get('pk')])

    def get_form_class(self):
        user = self.request.user
        if user == self.object.owner:
            return MailingRecipientForm
        raise PermissionDenied


class MailingRecipientDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = MailingRecipient
    template_name = 'mailing_recipient_confirm_delete.html'
    success_url = reverse_lazy('service:mailing_recipients')

    def test_func(self):
        """Проверяет, является ли пользователь владельцем получателя"""
        mailing_recipient = self.get_object()
        return self.request.user == mailing_recipient.owner


class MessageListView(LoginRequiredMixin, ListView):
    model = Message
    template_name = 'messages.html'

    def get_queryset(self):
        queryset = super().get_queryset()
        if (self.request.user.has_perm('service.can_moderate_messages') or self.request.user.is_superuser):
            return queryset
        return queryset.filter(owner=self.request.user)


class MessageDetailView(LoginRequiredMixin, DetailView):
    model = Message
    template_name = 'message.html'


class MessageCreateView(LoginRequiredMixin, CreateView):
    model = Message
    template_name = 'message_create.html'
    form_class = MessageForm
    success_url = reverse_lazy('service:messages')

    def form_valid(self, form):
        message = form.save()
        user = self.request.user
        message.owner = user
        message.save()
        return super().form_valid(form)


class MessageUpdateView(LoginRequiredMixin, UpdateView):
    model = Message
    template_name = 'message_update.html'
    form_class = MessageForm
    success_url = reverse_lazy('service:messages')

    def get_success_url(self):
        return reverse('service:message', args=[self.kwargs.get('pk')])

    def get_form_class(self):
        user = self.request.user
        if user == self.object.owner:
            return MessageForm
        raise PermissionDenied


class MessageDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Message
    template_name = 'message_confirm_delete.html'
    success_url = reverse_lazy('service:messages')

    def test_func(self):
        """Проверяет, является ли пользователь владельцем"""
        message = self.get_object()
        return self.request.user == message.owner


class NewsletterListView(LoginRequiredMixin, ListView):
    model = Newsletter
    template_name = 'newsletters.html'

    def get_queryset(self):
        queryset = get_news_letters_from_cashe()
        if (self.request.user.has_perm('service.can_moderate_newsletters') or self.request.user.is_superuser):
            return queryset
        return queryset.filter(owner=self.request.user)


class NewsletterDetailView(LoginRequiredMixin, DetailView):
    model = Newsletter
    template_name = 'newsletter.html'

    def post(self, request, *args, **kwargs):
        """Обработка отправки рассылки через интерфейс"""
        newsletter = self.get_object()

        if 'send_newsletter' in request.POST:
            try:
                count = newsletter.send_newsletter()
                messages.success(
                    request,
                    f'Рассылка успешно отправлена! Получателей: {count}'
                )
                AttemptedMailing.objects.create(attempted_at=str(datetime.now()), status='успешно',
                                                newsletter=newsletter)
            except Exception as e:
                messages.error(
                    request,
                    f'Ошибка при отправке рассылки: {str(e)}'
                )
                AttemptedMailing.objects.create(attempted_at=str(datetime.now()), status='не успешно',
                                                mail_response=str(e), newsletter=newsletter)

        return redirect('service:newsletter', pk=newsletter.pk)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return context


class NewsletterCreateView(LoginRequiredMixin, CreateView):
    model = Newsletter
    template_name = 'newsletter_create.html'
    form_class = NewsletterForm
    success_url = reverse_lazy('service:newsletters')

    def form_valid(self, form):
        newsletter = form.save()
        user = self.request.user
        newsletter.owner = user
        newsletter.save()
        return super().form_valid(form)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs.update({'request': self.request})
        return kwargs


class NewsletterUpdateView(LoginRequiredMixin, UpdateView):
    model = Newsletter
    template_name = 'newsletter_update.html'
    form_class = NewsletterForm
    success_url = reverse_lazy('service:newsletters')

    def get_success_url(self):
        return reverse('service:newsletter', args=[self.kwargs.get('pk')])

    def get_form_class(self):
        user = self.request.user
        if user == self.object.owner:
            return NewsletterForm
        raise PermissionDenied

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs.update({'request': self.request})
        return kwargs


class NewsletterDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Newsletter
    template_name = 'newsletter_confirm_delete.html'
    success_url = reverse_lazy('service:newsletters')

    def test_func(self):
        """Проверяет, является ли пользователь владельцем"""
        newsletter = self.get_object()
        return self.request.user == newsletter.owner


class AttemptedMailingListView(LoginRequiredMixin, ListView):
    model = AttemptedMailing
    template_name = 'attempted_mailings.html'

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.is_superuser:
            return queryset
        return queryset.filter(newsletter__owner=self.request.user)


class AttemptedMailingDetailView(LoginRequiredMixin, DetailView):
    model = AttemptedMailing
    template_name = 'attempted_mailing.html'


def deactivate_newsletters(request, pk):
    newsletter = get_object_or_404(Newsletter, pk=pk)

    # Проверка прав (например, только для суперпользователей или менеджеров)
    if not (request.user.is_superuser or request.user.has_perm('service.can_moderate_newsletters')):
        return HttpResponseRedirect(reverse('service:newsletters'))

    newsletter.status = 'Завершена'
    newsletter.save()

    return HttpResponseRedirect(reverse('service:newsletters'))

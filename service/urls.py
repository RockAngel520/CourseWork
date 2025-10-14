from django.urls import path

from service.apps import ServiceConfig
from service.views import HomeTemplateView, MailingRecipientListView, MailingRecipientDetailView, \
    MailingRecipientCreateView, MailingRecipientUpdateView, MailingRecipientDeleteView, MessageDeleteView, \
    MessageUpdateView, MessageListView, MessageDetailView, MessageCreateView, NewsletterListView, NewsletterDetailView, \
    NewsletterUpdateView, NewsletterDeleteView, NewsletterCreateView, AttemptedMailingListView, \
    AttemptedMailingDetailView, deactivate_newsletters

app_name = ServiceConfig.name

urlpatterns = [
    path('', HomeTemplateView.as_view(), name='home'),

    path('mailing_recipients/', MailingRecipientListView.as_view(), name='mailing_recipients'),
    path('mailing_recipients/<int:pk>/', MailingRecipientDetailView.as_view(), name='mailing_recipient'),
    path('mailing_recipients/update/<int:pk>/', MailingRecipientUpdateView.as_view(), name='mailing_recipient_update'),
    path('mailing_recipients/confirm_delete/<int:pk>/', MailingRecipientDeleteView.as_view(),
         name='mailing_recipient_confirm_delete'),
    path('mailing_recipients/create/', MailingRecipientCreateView.as_view(), name='mailing_recipient_create'),

    path('messages/', MessageListView.as_view(), name='messages'),
    path('messages/<int:pk>/', MessageDetailView.as_view(), name='message'),
    path('messages/update/<int:pk>/', MessageUpdateView.as_view(), name='message_update'),
    path('messages/confirm_delete/<int:pk>/', MessageDeleteView.as_view(),
         name='message_confirm_delete'),
    path('messages/create/', MessageCreateView.as_view(), name='message_create'),

    path('newsletters/', NewsletterListView.as_view(), name='newsletters'),
    path('newsletters/<int:pk>/', NewsletterDetailView.as_view(), name='newsletter'),
    path('newsletters/update/<int:pk>/', NewsletterUpdateView.as_view(), name='newsletter_update'),
    path('newsletters/confirm_delete/<int:pk>/', NewsletterDeleteView.as_view(),
         name='newsletter_confirm_delete'),
    path('newsletters/create/', NewsletterCreateView.as_view(), name='newsletter_create'),

    path('attempted_mailings/', AttemptedMailingListView.as_view(), name='attempted_mailings'),
    path('attempted_mailing/<int:pk>/', AttemptedMailingDetailView.as_view(), name='attempted_mailing'),

    path('deactivate_newsletters/<int:pk>/', deactivate_newsletters, name='deactivate_newsletters'),
]

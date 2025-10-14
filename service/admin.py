from django.contrib import admin

from .models import MailingRecipient, Message, Newsletter, AttemptedMailing


@admin.register(MailingRecipient)
class MailingRecipientAdmin(admin.ModelAdmin):
    list_display = ('email', 'name', 'comment')
    list_filter = ('comment',)
    search_fields = ('email', 'name',)


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('title',)
    search_fields = ('title',)


@admin.register(Newsletter)
class NewsletterAdmin(admin.ModelAdmin):
    list_display = ('started_at', 'finished_at', 'status', 'message')
    list_filter = ('started_at', 'finished_at', 'status',)
    search_fields = ('status', 'message')


@admin.register(AttemptedMailing)
class AttemptedMailingAdmin(admin.ModelAdmin):
    list_display = ('attempted_at', 'status', 'newsletter')
    list_filter = ('attempted_at', 'status',)
    search_fields = ('status', 'newsletter',)

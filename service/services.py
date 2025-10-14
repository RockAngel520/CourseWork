from django.core.cache import cache

from service.models import Newsletter, MailingRecipient
from config.settings import CACHE_ENEBLED


def get_news_letters_from_cashe():
    """Получает данные по рассылкам из кэша, если кэш пуст, получает данные из БД"""
    if not CACHE_ENEBLED:
        return Newsletter.objects.all()
    key = 'newsletters_list'
    newsletters = cache.get(key)
    if newsletters is not None:
        return newsletters
    newsletters = Newsletter.objects.all()
    cache.set(key, newsletters)
    return newsletters


class HomeService:

    @staticmethod
    def count_newsletters(user):
        newsletters = Newsletter.objects.filter(owner=user)
        # Если рассылок нет, возвращаем None
        if not newsletters.exists():
            return 0
        return newsletters.count()

    @staticmethod
    def count_active_newsletters(user):
        newsletters = Newsletter.objects.filter(status='Запущена', owner=user)
        # Если рассылок нет, возвращаем None
        if not newsletters.exists():
            return 0
        return newsletters.count()

    @staticmethod
    def count_unique_recipients(user):
        recipients = MailingRecipient.objects.filter(owner=user)
        # Если рассылок нет, возвращаем None
        if not recipients.exists():
            return 0
        return recipients.count()

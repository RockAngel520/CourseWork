from datetime import datetime

from django.core.management.base import BaseCommand
from service.models import Newsletter, AttemptedMailing


class Command(BaseCommand):

    def add_arguments(self, parser):
        parser.add_argument(
            'newsletter_id',
            type=int,
            help='ID рассылки для отправки'
        )

    def handle(self, *args, **options):
        newsletter_id = options['newsletter_id']

        try:
            newsletter = Newsletter.objects.get(id=newsletter_id)

            self.stdout.write(f'Начинаю отправку рассылки #{newsletter_id}...')

            count = newsletter.send_newsletter()

            self.stdout.write(
                self.style.SUCCESS(
                    f'Рассылка #{newsletter_id} успешно отправлена! '
                    f'Получателей: {count}'
                )
            )
            AttemptedMailing.objects.create(attempted_at=str(datetime.now()), status='успешно', newsletter=newsletter)
        except Newsletter.DoesNotExist:
            self.stdout.write(
                self.style.ERROR(f'Рассылка с ID #{newsletter_id} не найдена')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Ошибка при отправке: {str(e)}')
            )
            AttemptedMailing.objects.create(attempted_at=str(datetime.now()), status='не успешно',
                                            mail_response=str(e), newsletter=newsletter)

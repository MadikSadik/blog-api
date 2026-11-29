from celery import shared_task

from django.conf import settings
from django.core.mail import send_mail

from apps.blog.constants import NEW_COMMENT_MESSAGE, NEW_COMMENTS_SUBJECT
from apps.blog.models import Comment


@shared_task
def send_new_comment_email(comment_id: int) -> None:
    """Sends an email to the author of the post about a new comment"""
    comment = Comment.objects.select_related('post__author', 'author').get(id=comment_id)
    send_mail(
        subject=NEW_COMMENTS_SUBJECT.format(title=comment.post.title),
        message=NEW_COMMENT_MESSAGE.format(
            first_name=comment.author.first_name,
            last_name=comment.author.last_name,
            body=comment.body
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[comment.post.author.email],
    )

from django.utils.text import slugify

from apps.blog.constants import DEFAULT_SLUG, SLUG_BASE_MAX_LENGTH
from apps.blog.models import Post


def make_unique_slug(title: str) -> str:
    """my-post, my-post-2, my-post-3 ..."""
    base_slug = slugify(title)[:SLUG_BASE_MAX_LENGTH] or DEFAULT_SLUG
    slug = base_slug
    number = 2
    while Post.objects.filter(slug=slug).exists():
        slug = f'{base_slug}-{number}'
        number += 1
    return slug

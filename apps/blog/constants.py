CATEGORY_NAME_MAX_LENGTH = 100
TAG_NAME_LENGTH = 50
POST_TITLE_MAX_LENGTH = 200
POST_STATUS_MAX_LENGTH = 20

STATUS_DRAFT = 'draft'
STATUS_PUBLISHED = 'published'

DEFAULT_USERS = 20
DEFAULT_POSTS = 100
DEFAULT_COMMENTS = 500

NEGATIVE_NUMBER_ERROR = 'Argument --{name} must not be negative.'

SEED_PASSWORD = 'seedpass123'
SEED_EMAIL_DOMAIN = 'example.com'
INACTIVE_USER_RATIO = 0.1
STAFF_USER_RATIO = 0.1


CATEGORY_NAMES = (
    'Python',
    'Django',
    'DevOps',
    'Databases',
    'Frontend',
    'Machine Learning',
    'Testing',
    'Security',
)

TAG_NAMES = (
    'Tutorial',
    'Beginner',
    'Tips',
    'Performance',
    'Debugging',
    'Deployment',
    'Cloud',
    'Automation',
    'Open Source',
    'Algorithms',
    'Architecture',
    'Career',
    'Productivity',
    'Tools',
    'Refactoring',
    'Async',
    'Caching',
    'Scalability',
    'REST API',
)


PUBLISHED_POST_RATIO = 0.7
NO_CATEGORY_RATIO = 0.1
MAX_TAGS_PER_POST = 5
MIN_PARAGRAPHS = 3
MAX_PARAGRAPHS = 6
TITLE_WORDS = 6
SLUG_BASE_MAX_LENGTH = 40

NO_USERS_ERROR = 'Posts and comments need at least one user. Use --users.'


MIN_COMMENT_SENTENCES = 1
MAX_COMMENT_SENTENCES = 3
SUMMARY_LABEL_WIDTH = 12
SUMMARY_NUMBER_WIDTH = 5

NO_PUBLISHED_POSTS_ERROR = 'Comments need at least one published post. Use --posts.'


ENV_ID_LOCAL = 'local'
ENV_LABEL_LOCAL = 'Local'
ENV_LABEL_PROD = 'Production'
ENV_COLOR_LOCAL = 'warning'
ENV_COLOR_PROD = 'danger'

STATUS_FILTER_PARAM = 'status__exact'

COMMENT_BODY_PREVIEW_LENGTH = 60

POST_FILTER_PARAM = 'post__id__exact'

TOP_AUTHORS_LIMIT = 5
PERCENT = 100
CHART_BAR_COLOR = 'var(--color-primary-500)'


POST_DAYS_RANGE = 365
EDITED_POST_RATIO = 0.3
MIN_EDIT_DAYS = 1
MAX_EDIT_DAYS = 30


NEWEST_POSTS_LIMIT = 5
POSTS_PER_PAGE = 10
PREVIEW_ROWS = 5
CHANGING_QUERY_NUMBERS = (40, 41, 42, 43, 44)
UNKNOWN_QUERY_ERROR = 'Query #{number} does not exist.'

SAMPLE_DAYS = 30
NO_DATA_ERROR = 'The database is empty. Run: python manage.py seed'

EDITED_AFTER_HOURS = 1

UNCATEGORIZED = 'Uncategorized'
AVERAGE_DIGITS = 2

SAMPLE_MIN_POSTS = 10

NAME_SEPARATOR = ' '
HOT_COMMENTS = 10
NORMAL_COMMENTS = 3
POPULARITY_HOT = 'hot'
POPULARITY_NORMAL = 'normal'
POPULARITY_QUIET = 'quiet'

SAMPLE_TAG_NAME = 'Django ORM'

FEED_LIMIT = 50
TAGS_FEED_LIMIT = 20

CATEGORY_QUERY_PARAM = 'category'
DEFAULT_SLUG = 'post'

CATEGORIES_CACHE_KEY = 'categories'
TAGS_CACHE_KEY = 'tags'
CACHE_TIMEOUT = 60 * 10

NEW_COMMENTS_SUBJECT = 'New comment on "{title}"'
NEW_COMMENT_MESSAGE = '{first_name} {last_name} wrote:\n\n{body}'

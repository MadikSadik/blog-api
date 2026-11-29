# blog-api
Django projects

![ERD](docs/erd.png)

## Quick start

```bash
python manage.py migrate
python manage.py seed
python manage.py createsuperuser
python manage.py runserver
```

Then open http://127.0.0.1:8000/admin/ and log in.

## Seeding

The `seed` command fills the database with fake data (users, categories, tags, posts and comments).

```bash
python manage.py seed
python manage.py seed --users 50 --posts 300 --comments 1500
python manage.py seed --clear
```

| Argument | Description |
|---|---|
| `--users N` | Number of users to create |
| `--posts N` | Number of posts to create |
| `--comments N` | Number of comments to create |
| `--clear` | Delete existing data before seeding (superusers are kept) |

Notes:
- All arguments are optional and have default values.
- Negative numbers are rejected with an error.
- Seeded users have emails like `name.surname@example.com` and the password `seedpass123`.
- Posts get random dates in the last 365 days, and comments are created after their post.
- At the end the command prints a summary of what was created and how long it took.

## Admin
The admin panel uses [Django Unfold](https://github.com/unfoldadmin/django-unfold).
It has a sidebar, a status tab filter for posts and a "LOCAL" / "PROD" environment label.

### Dashboard
Cards with totals, a chart of posts per category, the top 5 authors and the published/drafts ratio.

![Dashboard](docs/screenshots/dashboard.png)

### Posts
Tabs (All / Published / Drafts), filters by status, category, tags, author and date,
search, bulk actions (publish, move to drafts) and a rich text editor for the body.
Comments are shown on the post page.

![Post list](docs/screenshots/post-list.png)

![Post edit](docs/screenshots/post-edit.png)

### Users
Active and staff status labels, number of posts per user, filters, search
and actions to activate or deactivate users.

![User list](docs/screenshots/user-list.png)

## Queries
The `queries` command runs the 50 ORM queries from `apps/blog/queries.py`
and shows the result and the number of SQL queries.

```bash
python manage.py queries                    # all queries except 40-44 (they change the data)
python manage.py queries --number 31        # only query 31 (works for 40-44 too)
python manage.py queries --number 6 --sql   # also print the SQL
```

Example:

```
$ python manage.py queries --number 31
#31 categories_with_post_count — 1 SQL query
  Machine Learning {'post_count': 17}
  Django {'post_count': 14}
  Security {'post_count': 12}
  DevOps {'post_count': 10}
  Python {'post_count': 9}
  (8 rows)
```

Queries 40–44 change the data. To get fresh data, run `python manage.py seed --clear`.

## API

URLs start with `/api/auths/v1/` or `/api/blog/v1/`. The answers are JSON.

| Method | URL | Who | What it does |
|--------|-----|-----|--------------|
| `POST` | `/api/auths/v1/users/register` | everyone | Creates a user |
| `POST` | `/api/auths/v1/users/login` | everyone | Email + password. The user in the body, the tokens in the headers |
| `POST` | `/api/auths/v1/token/refresh` | everyone | `{"refresh": "..."}` gives a new access token in the header |
| `GET`, `PATCH` | `/api/auths/v1/users/me` | logged in | Your profile. `PATCH` changes `first_name` and `last_name` |
| `GET` | `/api/blog/v1/categories` | everyone | All categories, A → Z |
| `GET` | `/api/blog/v1/tags` | everyone | All tags, A → Z |
| `GET` | `/api/blog/v1/posts` | everyone | Published posts, newest first, 10 per page. `?page=2`, `?category=<slug>` |
| `POST` | `/api/blog/v1/posts` | logged in | Creates a post. The author is the current user |
| `GET` | `/api/blog/v1/posts/<id>` | everyone | One post. A draft: only for its author |
| `PATCH` | `/api/blog/v1/posts/<id>` | the author | Changes the post |
| `DELETE` | `/api/blog/v1/posts/<id>` | the author or staff | Deletes the post |
| `GET` | `/api/blog/v1/posts/<id>/comments` | everyone | Comments of a published post, oldest first |
| `POST` | `/api/blog/v1/posts/<id>/comments` | logged in | Adds a comment to a published post |

### How to get a token

Log in. The tokens come in the **response headers** `X-Access-Token` and `X-Refresh-Token`, not in the body:

```bash
curl -i -X POST http://127.0.0.1:8000/api/auths/v1/users/login \
  -H "Content-Type: application/json" \
  -d '{"email": "emily.johnson@example.com", "password": "seedpass123"}'
```

Send the access token in every request that needs a login:

```
Authorization: Bearer <access token>
```

The access token lives 15 minutes, the refresh token 1 day. When the access token is old (`401`), send the refresh token to `/api/auths/v1/token/refresh` and take the new access token from the `X-Access-Token` header.

The users from `seed` have the password `seedpass123`.

## Redis and Celery

Redis keeps the cache (categories and tags, 10 minutes) and the queue for Celery.

Start Redis:

```bash
brew install redis && brew services start redis      # macOS
docker run -d --name blog-redis -p 6379:6379 redis:7   # Docker, any system
redis-cli ping                                        # must answer PONG
```

Add the address to `settings/.env`:

```
BLOG_REDIS_URL=redis://localhost:6379/0
```

Run the project (the worker in a second terminal):

```bash
python manage.py migrate
python manage.py seed
python manage.py runserver
celery -A settings worker --loglevel=info
```

On Windows add `--pool=solo` to the worker command. The worker doesn't reload the code: after a change in `tasks.py`, stop it with `Ctrl+C` and start it again.

When someone comments on a post, the author of the post gets an email (not for a comment on your own post). The emails are only printed in the **worker** terminal: the project uses the console email backend, so no real email is sent.
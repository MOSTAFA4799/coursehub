# CourseHub – Audit fixes (round 1)

All changes keep the existing architecture (apps `courses`, `emails`, `helpers`, `theme`).
Verified in a sandbox with Python 3.13 + the pinned requirements:
`manage.py check`, `makemigrations --check`, `check --deploy`, `collectstatic`,
26 automated tests (dev mode and production mode), and screenshots of the main pages.
NOT verified (needs your real credentials): sending real emails, Cloudinary playback of your real videos.

## Security
| File | Change | Why |
|---|---|---|
| `coursehub/settings.py` | `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, email, `NPM_BIN_PATH` read from `.env` | The old SECRET_KEY is in your GitHub history (commit 2f61203). DEBUG now defaults to **False**; the app refuses to start in production without a SECRET_KEY |
| `coursehub/settings.py` | HTTPS cookies, SSL redirect, proxy header, HSTS (0 by default), nosniff, referrer policy, X-Frame DENY, console logging | Django deployment checklist; `check --deploy` now only reports HSTS (left at 0 on purpose until HTTPS works) |
| `courses/services.py`, `courses/views.py` | **Lesson access control**: `Course.access` + `Lesson.can_preview` are enforced; the signed video URL is created only after the check. New page `templates/courses/access-required.html` (HTTP 403) | Before, anyone with a lesson link could watch any published lesson |
| `emails/services.py` | Login links: single use, expire after 30 min, older links are cancelled when a new one is requested, cooldown 60 s + max 5 per hour per email, SMTP errors handled, no emails/links printed to logs | Before: a link worked 4 times with no time limit, unlimited emails could be triggered, and `timqzone` typo |
| `emails/models.py` + migration `0007` | Token is `uuid4` (random) instead of `uuid1` (time + server MAC), indexed | Migration only changes the default for NEW tokens; existing rows untouched (tested on a copy of your DB) |
| `emails/views.py` | `session.cycle_key()` on login; failed link → `/login/` (was `/admin/`) | Prevents session fixation |
| `emails/admin.py` | Token hidden in admin | The token is a login credential |
| `helpers/_cloudinary/services.py` | Removed `print(url)` | It printed signed video URLs to the logs |

## Bugs fixed
| File | Bug |
|---|---|
| `templates/auth/login-logout.html` | `/login/` crashed (TemplateSyntaxError: tags split over lines) |
| `courses/models.py` `Lesson.get_thumbnail` | Course page crashed (`NameError: lesson_obj`) for a lesson with a video but no thumbnail; now shows a signed frame of the video |
| `courses/models.py` `get_public_id_prefix` | Wrong indentation of `return path` (affects folder names of FUTURE uploads only) |
| `courses/admin.py` | Course image never showed (`obj.image_admin` doesn't exist); admin video didn't play (private video not signed); `course_category` couldn't be edited |
| `templates/admin/base_site.html` | Removed debug `alert("Working")` on every admin page |
| `templates/emails/hx/form.html`, `emails/css.py` | Invisible login button / unstyled input (Flowbite v4 classes); unclosed `<div>` |
| `templates/base.html` | Django messages were set but never displayed |
| `theme/static_src/tailwind.config.js` | Classes in `emails/*.py` weren't scanned by Tailwind |

## Features / UI
- **Hero section** on the home page + latest courses + About section (`templates/home.html`, `coursehub/views.py`). The duplicate email form on the home page was removed (login lives at `/login/`).
- **Course detail page** redesigned: category / lesson count / access badges, "Start" CTA, locked/preview/coming-soon badges per lesson.
- Footer, `lang="en"`, meta description, URL names (`course_list`, `course_detail`, `lesson_detail`).
- `Course.is_coming_soon`, `__str__` methods, removed unused `get_image_thumbnail` / `get_image_detail`.

## Project files
- `.env.example` (new), `requirements.txt` (pinned, BOM removed, + `whitenoise`),
  `.gitignore` (ignores `local-cdn/` and `staticfiles/`; the built Tailwind CSS is now committed so the server doesn't need Node.js).
- Tests: `courses/tests.py`, `emails/tests.py` → `python manage.py test`

## Still pending (needs your decision)
1. **Rotate the SECRET_KEY** (new value in `.env`) – it is in your GitHub history.
2. Commit the ~20 untracked files/folders (emails app, helpers, templates, theme, migrations) – they are not on GitHub yet.
3. Optional migration: make `Course.public_id` unique (your DB copy has 0 duplicates).
4. Hosting choice + production database (Phase 5).

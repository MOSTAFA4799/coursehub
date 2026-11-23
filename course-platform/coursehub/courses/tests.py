import cloudinary
from django.test import TestCase, override_settings

from emails.models import Email

from .models import AccessRequirement, Course, Lesson, PublishStatus


@override_settings(CLOUDINARY_CLOUD_NAME="demo")
class CourseViewsTests(TestCase):
    """Run with:  python manage.py test courses"""

    def setUp(self):
        # Fake Cloudinary credentials: URLs are built locally, nothing is uploaded
        cloudinary.config(cloud_name="demo", api_key="test-key", api_secret="test-secret")

        self.course = Course.objects.create(
            title="Clinical Research Basics",
            description="Intro course",
            status=PublishStatus.PUBLISHED,
            access=AccessRequirement.EMAIL_REQUIRED,
        )
        self.lesson = Lesson.objects.create(
            course=self.course,
            title="Lesson 1",
            description="First lesson",
            status=PublishStatus.PUBLISHED,
            video="video/private/v1/sample.mp4",  # video but NO thumbnail
            order=1,
        )
        self.preview = Lesson.objects.create(
            course=self.course,
            title="Free preview",
            description="Open to all",
            status=PublishStatus.PUBLISHED,
            can_preview=True,
            order=0,
        )
        self.draft_course = Course.objects.create(
            title="Draft course", description="hidden", status=PublishStatus.DRAFT
        )

    def login_with_email(self, address="student@example.com"):
        email = Email.objects.create(email=address)
        session = self.client.session
        session["email_id"] = str(email.id)
        session.save()
        return email

    # --- pages load -------------------------------------------------------
    def test_home_page_shows_hero_and_published_courses_only(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Browse courses")
        self.assertContains(response, "Clinical Research Basics")
        self.assertNotContains(response, "Draft course")

    def test_course_list_hides_drafts(self):
        response = self.client.get("/courses/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Clinical Research Basics")
        self.assertNotContains(response, "Draft course")

    def test_course_detail_works_when_lesson_has_video_but_no_thumbnail(self):
        # Previously crashed with NameError in Lesson.get_thumbnail()
        response = self.client.get(self.course.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Lesson 1")

    def test_draft_course_returns_404(self):
        response = self.client.get(self.draft_course.get_absolute_url())
        self.assertEqual(response.status_code, 404)

    def test_login_page_renders(self):
        response = self.client.get("/login/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Sign in to your account")

    # --- access control ---------------------------------------------------
    def test_email_required_lesson_blocked_for_anonymous_visitor(self):
        response = self.client.get(self.lesson.get_absolute_url())
        self.assertEqual(response.status_code, 403)
        # No signed video URL may be sent to a visitor without access
        self.assertNotContains(response, "res.cloudinary.com/demo/video", status_code=403)

    def test_email_required_lesson_allowed_after_email_login(self):
        self.login_with_email()
        response = self.client.get(self.lesson.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'data-video-url="https://res.cloudinary.com/demo/video/private/s--')

    def test_free_preview_lesson_open_to_everyone(self):
        response = self.client.get(self.preview.get_absolute_url())
        self.assertEqual(response.status_code, 200)

    def test_inactive_email_has_no_access(self):
        email = self.login_with_email()
        email.active = False
        email.save()
        response = self.client.get(self.lesson.get_absolute_url())
        self.assertEqual(response.status_code, 403)

    def test_anyone_course_is_open(self):
        self.course.access = AccessRequirement.ANYONE
        self.course.save()
        response = self.client.get(self.lesson.get_absolute_url())
        self.assertEqual(response.status_code, 200)

    def test_coming_soon_lesson_shows_coming_soon_page(self):
        self.lesson.status = PublishStatus.COMING_SOON
        self.lesson.save()
        response = self.client.get(self.lesson.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Coming soon")

    def test_draft_lesson_returns_404(self):
        self.lesson.status = PublishStatus.DRAFT
        self.lesson.save()
        response = self.client.get(self.lesson.get_absolute_url())
        self.assertEqual(response.status_code, 404)


class ModelTests(TestCase):
    def test_public_id_generated_from_title(self):
        course = Course.objects.create(title="My Course", description="x")
        self.assertTrue(course.public_id.startswith("my-course-"))

    def test_public_id_prefix_uses_path(self):
        from .models import get_public_id_prefix

        course = Course.objects.create(title="My Course", description="x")
        self.assertEqual(get_public_id_prefix(course), f"courses/{course.public_id}")

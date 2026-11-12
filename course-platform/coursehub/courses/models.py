from django.db import models
"""
-Courses:
        -title
        -description
        -thumbnail
        -access:
            -anyone
            -email required
            -user required
        -status:
             -draft
             -published
             -comingsoon    
"""
class AccessRequirement(models.TextChoices):
    ANYONE = 'anyone', 'Anyone'
    EMAIL_REQUIRED = 'email_required', 'Email Required'
    USER_REQUIRED = 'user_required', 'User Required'

class PublishStatus(models.TextChoices):
    DRAFT = 'draft', 'Draft'
    PUBLISHED = 'pub', 'Published'
    COMING_SOON = 'soon', 'Coming Soon'
class Course(models.Model):
    title = models.CharField(max_length=120 ,blank=True,null=True)
    description = models.TextField()
    status = models.CharField(max_length=10, choices=PublishStatus.choices,default=PublishStatus.DRAFT)
    access = models.CharField(max_length=20, choices=AccessRequirement.choices,default=AccessRequirement.ANYONE)
    @property
    def is_published(self):
        return self.status == PublishStatus.PUBLISHED
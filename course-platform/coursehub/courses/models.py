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

def handel_upload(isntance, filename):
    return f"{filename}"


class Course(models.Model):
    title = models.CharField(max_length=120 ,blank=True,null=True)
    description = models.TextField()
    image = models.ImageField(upload_to=handel_upload , blank=True,null=True)
    status = models.CharField(max_length=10, choices=PublishStatus.choices,default=PublishStatus.DRAFT)
    access = models.CharField(max_length=14, choices=AccessRequirement.choices,default=AccessRequirement.EMAIL_REQUIRED)
    @property
    def is_published(self):
        return self.status == PublishStatus.PUBLISHED
from zoneinfo import available_timezones

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _

VALID_TIMEZONES = available_timezones()


def validate_timezone(value):
    if value not in VALID_TIMEZONES:
        raise ValidationError(
            _("%(value)s is not a valid time zone."),
            params={"value": value},
        )


class Church(models.Model):
    name = models.CharField(_("name"), max_length=200)
    slug = models.SlugField(_("slug"), blank=True, max_length=200, unique=True)
    timezone = models.CharField(
        _("time zone"), max_length=50, default="America/Chicago", validators=[validate_timezone]
    )
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name) or "church"
            candidate = base
            n = 2
            while Church.objects.filter(slug=candidate).exists():
                candidate = f"{base}-{n}"
                n += 1
            self.slug = candidate
        super().save(*args, **kwargs)


class TenantQuerySet(models.QuerySet):
    def for_church(self, church):
        return self.filter(church=church)


class TenantModel(models.Model):
    church = models.ForeignKey(
        Church,
        on_delete=models.CASCADE,
        related_name="%(class)ss",
        verbose_name=_("church"),
    )

    objects = TenantQuerySet.as_manager()

    class Meta:
        abstract = True


class Membership(TenantModel):
    class Role(models.TextChoices):
        PASTOR = "pastor", _("Pastor/Admin")
        TREASURER = "treasurer", _("Treasurer")
        STAFF = "staff", _("Staff")
        VOLUNTEER = "volunteer", _("Volunteer")

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="memberships",
        verbose_name=_("user"),
    )
    church = models.ForeignKey(
        Church,
        on_delete=models.CASCADE,
        related_name="memberships",
        verbose_name=_("church"),
    )
    role = models.CharField(
        _("role"),
        max_length=20,
        choices=Role.choices,
        default=Role.VOLUNTEER,
    )
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "church"], name="unique_user_per_church")
        ]

    def __str__(self):
        return f"{self.user} - {self.church} ({self.get_role_display()})"

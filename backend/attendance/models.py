from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from churches.models import TenantModel


class Service(TenantModel):
    class Day(models.IntegerChoices):
        MONDAY = 0, _("Monday")
        TUESDAY = 1, _("Tuesday")
        WEDNESDAY = 2, _("Wednesday")
        THURSDAY = 3, _("Thursday")
        FRIDAY = 4, _("Friday")
        SATURDAY = 5, _("Saturday")
        SUNDAY = 6, _("Sunday")

    name = models.CharField(_("name"), max_length=100)
    day_of_week = models.IntegerField(_("day"), choices=Day.choices)
    start_time = models.TimeField(_("start time"))
    is_active = models.BooleanField(_("active"), default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["church", "name"], name="unique_service_name_per_church"
            )
        ]

    def __str__(self):
        return self.name


class AttendanceRecord(TenantModel):
    service = models.ForeignKey(
        Service,
        on_delete=models.PROTECT,
        related_name="records",
        verbose_name=_("service"),
    )
    date = models.DateField(_("date"))
    headcount = models.PositiveIntegerField(_("headcount"))
    notes = models.TextField(_("notes"), blank=True)
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="attendance_records",
        verbose_name=_("recorded by"),
    )
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["service", "date"], name="unique_attendance_record_per_service_per_date"
            )
        ]

    def __str__(self):
        return f"{self.service} - {self.date}: {self.headcount}"

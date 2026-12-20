"""Gym Management System - 4 tables.

    Membership --(1:N)--> Member <--(1:N)-- Trainer
    Member     --(1:N)--> Payment
"""
from datetime import date
from decimal import Decimal

from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models

# Phone: optional '+', then 10 to 15 digits.
phone_validator = RegexValidator(
    regex=r"^\+?\d{10,15}$",
    message="Enter a valid phone number: 10 to 15 digits, with an optional leading '+'.",
)

GENDER_CHOICES = [
    ("Male", "Male"),
    ("Female", "Female"),
    ("Other", "Other"),
]

PAYMENT_METHOD_CHOICES = [
    ("Cash", "Cash"),
    ("Card", "Card"),
    ("Online", "Online / UPI"),
    ("Bank Transfer", "Bank Transfer"),
]


class Membership(models.Model):
    membership_id = models.AutoField(primary_key=True)
    plan_name = models.CharField(max_length=100)
    duration = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        help_text="In months (e.g. 1, 3, 12)",
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )

    class Meta:
        db_table = "Membership"
        ordering = ["membership_id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(duration__gt=0),
                name="chk_membership_duration_positive",
            ),
            models.CheckConstraint(
                condition=models.Q(price__gt=0),
                name="chk_membership_price_positive",
            ),
        ]

    def __str__(self):
        return self.plan_name


class Trainer(models.Model):
    trainer_id = models.AutoField(primary_key=True)
    trainer_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15, validators=[phone_validator])
    specialization = models.CharField(max_length=100)

    class Meta:
        db_table = "Trainer"
        ordering = ["trainer_name"]

    def __str__(self):
        return self.trainer_name


class Member(models.Model):
    member_id = models.AutoField(primary_key=True)
    member_name = models.CharField(max_length=100)
    father_name = models.CharField(max_length=100)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    age = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(120)],
    )
    phone = models.CharField(max_length=15, validators=[phone_validator])
    address = models.TextField()
    # PROTECT: a membership or trainer that still has members cannot be deleted.
    membership = models.ForeignKey(
        Membership,
        on_delete=models.PROTECT,
        related_name="members",
    )
    trainer = models.ForeignKey(
        Trainer,
        on_delete=models.PROTECT,
        related_name="members",
    )

    class Meta:
        db_table = "Member"
        ordering = ["member_name"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(age__gt=0),
                name="chk_member_age_positive",
            ),
        ]

    def __str__(self):
        return self.member_name


class Payment(models.Model):
    payment_id = models.AutoField(primary_key=True)
    # PROTECT: payment records must not be removed when a member is deleted.
    member = models.ForeignKey(
        Member,
        on_delete=models.PROTECT,
        related_name="payments",
    )
    payment_date = models.DateField(default=date.today)
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES)

    class Meta:
        db_table = "Payment"
        ordering = ["-payment_date", "payment_id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(amount__gt=0),
                name="chk_payment_amount_positive",
            ),
        ]

    def __str__(self):
        return f"Payment #{self.pk} - {self.amount}"

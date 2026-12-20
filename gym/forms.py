from datetime import date
from decimal import Decimal

from django import forms

from .models import (
    GENDER_CHOICES,
    PAYMENT_METHOD_CHOICES,
    Member,
    Membership,
    Payment,
    Trainer,
    phone_validator,
)


class DateInput(forms.DateInput):
    input_type = "date"


# ---------------------------------------------------------------------------
# CRUD forms (one ModelForm per table)
# ---------------------------------------------------------------------------
class MembershipForm(forms.ModelForm):
    class Meta:
        model = Membership
        fields = ["plan_name", "duration", "price"]


class TrainerForm(forms.ModelForm):
    class Meta:
        model = Trainer
        fields = ["trainer_name", "phone", "specialization"]


class MemberForm(forms.ModelForm):
    class Meta:
        model = Member
        fields = [
            "member_name",
            "father_name",
            "gender",
            "age",
            "phone",
            "address",
            "membership",  # Foreign Key - dropdown se valid membership select hogi
            "trainer",     # Foreign Key - dropdown se valid trainer select hoga
        ]
        widgets = {"address": forms.Textarea(attrs={"rows": 2})}


class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ["member", "payment_date", "amount", "payment_method"]
        widgets = {"payment_date": DateInput()}


# ---------------------------------------------------------------------------
# Main "Gym Registration Form" (Home page): one form that fills all 4 tables
# ---------------------------------------------------------------------------
class GymRegistrationForm(forms.Form):
    # Membership details
    plan_name = forms.CharField(max_length=100, label="Plan Name")
    duration = forms.IntegerField(min_value=1, label="Duration (months)")
    price = forms.DecimalField(
        max_digits=10, decimal_places=2, min_value=Decimal("0.01"), label="Price"
    )

    # Trainer Details
    trainer_name = forms.CharField(max_length=100, label="Trainer Name")
    trainer_phone = forms.CharField(max_length=15, label="Trainer Phone")
    specialization = forms.CharField(max_length=100, label="Specialization")

    # Member Details
    member_name = forms.CharField(max_length=100, label="Member Name")
    father_name = forms.CharField(max_length=100, label="Father Name")
    gender = forms.ChoiceField(choices=GENDER_CHOICES, label="Gender")
    age = forms.IntegerField(min_value=1, max_value=120, label="Age")
    member_phone = forms.CharField(max_length=15, label="Member Phone")
    address = forms.CharField(widget=forms.Textarea(attrs={"rows": 2}), label="Address")

    # Payment Details
    payment_date = forms.DateField(
        widget=DateInput(), initial=date.today, label="Payment Date"
    )
    amount = forms.DecimalField(
        max_digits=10, decimal_places=2, min_value=Decimal("0.01"), label="Amount"
    )
    payment_method = forms.ChoiceField(
        choices=PAYMENT_METHOD_CHOICES, label="Payment Method"
    )

    def clean_trainer_phone(self):
        value = self.cleaned_data["trainer_phone"].strip()
        phone_validator(value)
        return value

    def clean_member_phone(self):
        value = self.cleaned_data["member_phone"].strip()
        phone_validator(value)
        return value

    def clean_plan_name(self):
        return self.cleaned_data["plan_name"].strip()

    def clean_member_name(self):
        return self.cleaned_data["member_name"].strip()


from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import authenticate
from django.core.exceptions import ValidationError
from django.db.models import F, Value,  Exists, OuterRef
from django.db.models.functions import Concat, Trim
from django.utils import timezone
from .models import (
    MemberProfile,
    Subscription,
    Attendance,
    MembershipPlan,
    TrainerApplication,
    TrainerProfile,
    Exercise,
    WorkoutPlan,
    WorkoutExercise,
)


# =========================================================
# SIGNUP FORM
# Username = First Name + Last Name
# Example: Harshil Agarwal
# =========================================================

class SignupForm(UserCreationForm):

    username = forms.CharField(
        required=False,
        max_length=150,
        widget=forms.HiddenInput()
    )

    first_name = forms.CharField(
        max_length=150,
        label="First Name",
        widget=forms.TextInput(attrs={
            "placeholder": "Enter your first name"
        })
    )

    last_name = forms.CharField(
        max_length=150,
        required=False,
        label="Last Name",
        widget=forms.TextInput(attrs={
            "placeholder": "Enter your last name"
        })
    )

    email = forms.EmailField(
        label="Email Address",
        widget=forms.EmailInput(attrs={
            "placeholder": "Enter your email address"
        })
    )

    phone = forms.CharField(
        max_length=10,
        min_length=10,
        label="Phone Number",
        widget=forms.TextInput(attrs={
            "placeholder": "Enter your 10-digit phone number",
            "maxlength": "10",
            "inputmode": "numeric"
        })
    )

    date_of_birth = forms.DateField(
        label="Date of Birth",
        widget=forms.DateInput(attrs={
            "type": "date"
        })
    )

    fitness_goal = forms.ChoiceField(
        label="Fitness Goal",
        choices=[
            ("", "Select your fitness goal"),
            ("Weight Loss", "Weight Loss"),
            ("Weight Gain", "Weight Gain"),
            ("Muscle Building", "Muscle Building"),
            ("Strength Training", "Strength Training"),
            ("General Fitness", "General Fitness"),
            ("Body Toning", "Body Toning"),
            ("Improving Stamina", "Improving Stamina"),
            ("Cardiovascular Fitness", "Cardiovascular Fitness"),
            ("Improving Flexibility", "Improving Flexibility"),
            ("Sports Performance", "Sports Performance"),
            ("Posture Improvement", "Posture Improvement"),
            ("Stress Relief", "Stress Relief"),
            ("Overall Health and Wellness", "Overall Health and Wellness"),
        ],
        widget=forms.Select()
    )

    class Meta:
        model = User
        fields = (
            "username",
            "first_name",
            "last_name",
            "email",
            "date_of_birth",
            "fitness_goal",
            "phone",
            "password1",
            "password2",
        )

    def clean(self):
        cleaned_data = super().clean()

        first_name = cleaned_data.get("first_name", "").strip()
        last_name = cleaned_data.get("last_name", "").strip()

        if not first_name:
            return cleaned_data

        # Generate username using the actual full name
        username = " ".join(
            part for part in [first_name, last_name] if part
        )

        if len(username) > 150:
            self.add_error(
                "first_name",
                "Your full name is too long."
            )
            return cleaned_data

        # Prevent duplicate full names
        duplicate_name = User.objects.filter(
            first_name__iexact=first_name,
            last_name__iexact=last_name
        ).exists()

        duplicate_username = User.objects.filter(
            username__iexact=username
        ).exists()

        if duplicate_name or duplicate_username:
            self.add_error(
                "first_name",
                "An account with this full name already exists."
            )
            return cleaned_data

        cleaned_data["username"] = username

        return cleaned_data

    def _get_validation_exclusions(self):
        exclude = super()._get_validation_exclusions()

        # Allow spaces in the username.
        # Uniqueness is checked manually in clean().
        exclude.add("username")

        return exclude

    def clean_phone(self):
        phone = self.cleaned_data["phone"]

        if not phone.isdigit() or len(phone) != 10:
            raise forms.ValidationError(
                "Phone number must contain exactly 10 digits."
            )

        if MemberProfile.objects.filter(phone=phone).exists():
            raise forms.ValidationError(
                "This phone number is already registered."
            )

        return phone



class FullNameAuthenticationForm(AuthenticationForm):

    username = forms.CharField(
        label="Username",
        max_length=150,
        widget=forms.TextInput(attrs={
            "placeholder": "Enter username or full name",
            "autocomplete": "username",
            "autofocus": True,
        })
    )

    error_messages = {
        **AuthenticationForm.error_messages,
        "invalid_login": "Please enter a correct username or full name and password.",
    }

    def clean(self):
        login_name = self.cleaned_data.get("username", "").strip()
        password = self.cleaned_data.get("password")

        if not login_name or not password:
            raise ValidationError(
                self.error_messages["invalid_login"],
                code="invalid_login"
            )

        login_name = " ".join(login_name.split())

        # 1. First check the exact username.
        user = User.objects.filter(
            username__iexact=login_name
        ).first()

        # 2. If username does not exist, search by full name.
        if user is None:

            matching_users = User.objects.annotate(
                display_name=Trim(
                    Concat(
                        F("first_name"),
                        Value(" "),
                        F("last_name")
                    )
                )
            ).filter(
                display_name__iexact=login_name
            )

            valid_users = [
                candidate
                for candidate in matching_users
                if candidate.check_password(password)
            ]

            if len(valid_users) == 1:
                user = valid_users[0]

            elif len(valid_users) > 1:
                raise ValidationError(
                    "Multiple accounts have this name. Please use your username.",
                    code="ambiguous_login"
                )

        # 3. Reject if no account matches.
        if user is None:
            raise ValidationError(
                self.error_messages["invalid_login"],
                code="invalid_login"
            )

        # 4. Authenticate using the actual database username.
        self.user_cache = authenticate(
            request=self.request,
            username=user.username,
            password=password
        )

        if self.user_cache is None:
            raise ValidationError(
                self.error_messages["invalid_login"],
                code="invalid_login"
            )

        self.confirm_login_allowed(self.user_cache)

        return self.cleaned_data


# =========================================================
# SUBSCRIPTION FORM
# Display member names instead of Member 1, Member 2
# =========================================================

class SubscriptionForm(forms.ModelForm):

    member = forms.ModelChoiceField(
        queryset=MemberProfile.objects.select_related(
            "profile__user"
        ).all(),
        empty_label="Select a member",
        label="Member"
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["member"].label_from_instance = (
            lambda member: (
                member.profile.user.get_full_name().strip()
                or member.profile.user.username
            )
        )

    class Meta:
        model = Subscription
        fields = [
            "member",
            "plan",
            "start_date",
            "end_date",
            "status",
        ]

        widgets = {
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
        }


# =========================================================
# ATTENDANCE FORM
# Display member names instead of Member 1, Member 2
# =========================================================


class AttendanceForm(forms.ModelForm):

    member = forms.ModelChoiceField(
        queryset=MemberProfile.objects.none(),
        empty_label="Select a member",
        label="Member"
    )

    class Meta:
        model = Attendance
        fields = ["member", "attendance_date", "status"]

        widgets = {
            "attendance_date": forms.DateInput(
                attrs={"type": "date"}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        today = timezone.localdate()

        active_subscriptions = Subscription.objects.filter(
            member=OuterRef("pk"),
            status="active",
            start_date__lte=today,
            end_date__gte=today,
        )

        self.fields["member"].queryset = (
            MemberProfile.objects
            .select_related("profile__user")
            .annotate(
                has_active_membership=Exists(active_subscriptions)
            )
            .filter(has_active_membership=True)
            .order_by(
                "profile__user__first_name",
                "profile__user__last_name"
            )
        )

        self.fields["member"].label_from_instance = (
            lambda member: (
                member.profile.user.get_full_name().strip()
                or member.profile.user.username
            )
        )

    def clean(self):
        cleaned_data = super().clean()

        member = cleaned_data.get("member")
        attendance_date = cleaned_data.get("attendance_date")

        if member and attendance_date:

            has_active_membership = Subscription.objects.filter(
                member=member,
                status="active",
                start_date__lte=attendance_date,
                end_date__gte=attendance_date,
            ).exists()

            if not has_active_membership:
                self.add_error(
                    "member",
                    "Attendance cannot be recorded. "
                    "This member does not have an active membership "
                    "on the selected date."
                )

        return cleaned_data

# =========================================================
# MEMBERSHIP PLAN FORM
# =========================================================

class PlanForm(forms.ModelForm):

    class Meta:
        model = MembershipPlan
        fields = [
            "name",
            "price",
            "duration_months",
            "description",
            "active",
        ]


# =========================================================
# TRAINER APPLICATION FORM
# =========================================================

class TrainerApplicationForm(forms.ModelForm):

    specialization = forms.CharField(
        max_length=100,
        label="Area of Specialization",
        widget=forms.TextInput(attrs={
            "placeholder": "e.g. Weight Training, Yoga, Zumba"
        })
    )

    certification_details = forms.CharField(
        max_length=150,
        label="Certification Details",
        widget=forms.Textarea(attrs={
            "rows": 3,
            "placeholder": "Enter your qualifications or certifications"
        })
    )

    experience_years = forms.IntegerField(
        min_value=0,
        label="Experience (Years)",
        widget=forms.NumberInput(attrs={
            "min": "0",
            "placeholder": "Enter your experience in years"
        })
    )

    class Meta:
        model = TrainerApplication
        fields = [
            "specialization",
            "certification_details",
            "experience_years",
        ]


# =========================================================
# TRAINER PROFILE FORM
# =========================================================

class TrainerProfileForm(forms.ModelForm):

    class Meta:
        model = TrainerProfile
        fields = [
            "specialization",
            "certification",
            "experience_years",
        ]

        widgets = {
            "specialization": forms.TextInput(attrs={
                "placeholder": "Enter your specialization",
            }),
            "certification": forms.TextInput(attrs={
                "placeholder": "Enter your certification",
            }),
            "experience_years": forms.NumberInput(attrs={
                "min": 0,
                "placeholder": "Years of experience",
            }),
        }


# =========================================================
# MEMBER PROFILE FORM
# =========================================================

class MemberProfileForm(forms.ModelForm):

    class Meta:
        model = MemberProfile
        fields = [
            "phone",
            "date_of_birth",
            "fitness_goal",
        ]

        widgets = {
            "phone": forms.TextInput(attrs={
                "placeholder": "Enter your phone number",
            }),
            "date_of_birth": forms.DateInput(attrs={
                "type": "date",
            }),
            "fitness_goal": forms.TextInput(attrs={
                "placeholder": "Enter your fitness goal",
            }),
        }

# =========================================================
# ADMIN: EDIT EXISTING TRAINER DETAILS
# =========================================================

class AdminTrainerForm(forms.ModelForm):

    first_name = forms.CharField(
        max_length=150,
        label="First Name"
    )

    last_name = forms.CharField(
        max_length=150,
        required=False,
        label="Last Name"
    )

    email = forms.EmailField(
        label="Email Address"
    )

    class Meta:
        model = TrainerProfile
        fields = [
            "specialization",
            "certification",
            "experience_years",
        ]

        widgets = {
            "specialization": forms.TextInput(attrs={
                "placeholder": "Enter specialization"
            }),
            "certification": forms.TextInput(attrs={
                "placeholder": "Enter certification"
            }),
            "experience_years": forms.NumberInput(attrs={
                "min": 0
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance and self.instance.pk:
            user = self.instance.profile.user

            self.fields["first_name"].initial = user.first_name
            self.fields["last_name"].initial = user.last_name
            self.fields["email"].initial = user.email

    def save(self, commit=True):
        trainer = super().save(commit=False)

        if commit:
            user = trainer.profile.user

            user.first_name = self.cleaned_data["first_name"].strip()
            user.last_name = self.cleaned_data["last_name"].strip()
            user.email = self.cleaned_data["email"].strip()

            user.save()
            trainer.save()

        return trainer


# =========================================================
# ADMIN: CREATE AND EDIT WORKOUT PLANS
# =========================================================

class WorkoutPlanForm(forms.ModelForm):

    exercises = forms.ModelMultipleChoiceField(
        queryset=Exercise.objects.all().order_by("exercise_name"),
        required=False,
        widget=forms.SelectMultiple(attrs={
            "size": 8
        }),
        label="Select Exercises"
    )

    class Meta:
        model = WorkoutPlan
        fields = [
            "workout_name",
            "trainer",
            "member",
            "start_date",
            "end_date",
            "notes",
        ]

        widgets = {
            "start_date": forms.DateInput(attrs={
                "type": "date"
            }),
            "end_date": forms.DateInput(attrs={
                "type": "date"
            }),
            "notes": forms.Textarea(attrs={
                "rows": 3,
                "placeholder": "Enter workout instructions or notes"
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["trainer"].queryset = (
            TrainerProfile.objects
            .select_related("profile__user")
            .order_by("profile__user__first_name")
        )

        self.fields["member"].queryset = (
            MemberProfile.objects
            .select_related("profile__user")
            .order_by("profile__user__first_name")
        )

        self.fields["trainer"].label_from_instance = (
            lambda trainer: (
                trainer.profile.user.get_full_name().strip()
                or trainer.profile.user.username
            )
        )

        self.fields["member"].label_from_instance = (
            lambda member: (
                member.profile.user.get_full_name().strip()
                or member.profile.user.username
            )
        )

        if self.instance and self.instance.pk:
            self.fields["exercises"].initial = (
                self.instance.exercises.all()
            )

    def clean(self):
        cleaned_data = super().clean()

        start_date = cleaned_data.get("start_date")
        end_date = cleaned_data.get("end_date")

        if start_date and end_date and end_date < start_date:
            self.add_error(
                "end_date",
                "End date cannot be earlier than start date."
            )

        return cleaned_data

    def save(self, commit=True):
        workout = super().save(commit=False)

        if commit:
            workout.save()

            # Replace the old exercise selections with the new ones.
            WorkoutExercise.objects.filter(
                workout=workout
            ).delete()

            selected_exercises = self.cleaned_data.get(
                "exercises"
            )

            WorkoutExercise.objects.bulk_create([
                WorkoutExercise(
                    workout=workout,
                    exercise=exercise,
                    sets=3,
                    repetitions=10
                )
                for exercise in selected_exercises
            ])

        return workout
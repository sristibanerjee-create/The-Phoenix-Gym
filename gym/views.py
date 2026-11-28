
import calendar
from datetime import date, timedelta
from django.db import transaction
from django.views.decorators.http import require_POST, require_GET
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.views import LoginView
from django.contrib import messages
from django.http import JsonResponse
from django.urls import reverse
from django.contrib.auth.models import Group
from django.utils import timezone
from django.db import IntegrityError, transaction

from .forms import (
    SignupForm,
    FullNameAuthenticationForm,
    SubscriptionForm,
    AttendanceForm,
    PlanForm,
    TrainerApplicationForm,
    TrainerProfileForm,
    MemberProfileForm,
    AdminTrainerForm,
    WorkoutPlanForm,
)

from .models import (
    UserProfile,
    MemberProfile,
    TrainerProfile,
    Subscription,
    MembershipPlan,
    Attendance,
    ProgressRecord,
    TrainerApplication,
    WorkoutPlan,
    Exercise,
    WorkoutExercise,
)


# =========================================================
# LOGIN VIEW
# Users can log in using their actual full name.
# Example: Harshil Agarwal
# =========================================================

class GymLoginView(LoginView):
    template_name = "gym/login.html"
    authentication_form = FullNameAuthenticationForm

    def get_success_url(self):
        return reverse("dashboard")


# =========================================================
# ROLE CHECKING FUNCTIONS
# =========================================================

def is_admin(user):
    return user.is_superuser or user.groups.filter(
        name="Admin"
    ).exists()


def has_role(user, role):
    if not user.is_authenticated:
        return False

    try:
        return user.gym_profile.role == role
    except UserProfile.DoesNotExist:
        return False


def is_trainer(user):
    return has_role(user, "trainer")


# =========================================================
# HOME PAGE
# =========================================================

def home(request):
    plans = MembershipPlan.objects.filter(active=True)

    return render(
        request,
        "gym/home.html",
        {"plans": plans},
    )


# =========================================================
# CALCULATE MEMBERSHIP END DATE
# =========================================================

def add_months(start_date, months):
    month_index = start_date.month - 1 + months
    year = start_date.year + month_index // 12
    month = month_index % 12 + 1

    day = min(
        start_date.day,
        calendar.monthrange(year, month)[1]
    )

    return date(year, month, day)


# =========================================================
# MEMBER: CHOOSE A MEMBERSHIP PLAN
# =========================================================

@login_required
def member_choose_plan(request, plan_id):

    # Only members can select membership plans
    if not has_role(request.user, "member"):
        messages.error(
            request,
            "Only members can choose membership plans."
        )
        return redirect("dashboard")

    member = get_object_or_404(
        MemberProfile,
        profile__user=request.user,
    )

    plan = get_object_or_404(
        MembershipPlan,
        plan_id=plan_id,
        active=True,
    )

    today = timezone.localdate()

    # Prevent overlapping active memberships
    existing_membership = (
        Subscription.objects
        .filter(
            member=member,
            status="active",
            end_date__gte=today,
        )
        .select_related("plan")
        .first()
    )

    if existing_membership:
        messages.info(
            request,
            f"You already have an active membership "
            f"({existing_membership.plan.name}). "
            "Please contact the gym administrator to change your plan."
        )
        return redirect("dashboard")

    # Confirm plan selection
    if request.method == "POST":

        start_date = today

        end_date = (
            add_months(start_date, plan.duration_months)
            - timedelta(days=1)
        )

        Subscription.objects.create(
            member=member,
            plan=plan,
            start_date=start_date,
            end_date=end_date,
            status="active",
        )

        messages.success(
            request,
            f"Congratulations! Your {plan.name} membership "
            "has been activated successfully."
        )

        return redirect("dashboard")

    return render(
        request,
        "gym/member_choose_plan.html",
        {
            "plan": plan,
            "member": member,
        }
    )


# =========================================================
# HELPER: CALCULATE MEMBERSHIP END DATE
# =========================================================

def calculate_membership_end_date(start_date, months):

    month_index = start_date.month - 1 + months
    year = start_date.year + month_index // 12
    month = month_index % 12 + 1

    day = min(
        start_date.day,
        calendar.monthrange(year, month)[1]
    )

    return date(year, month, day) - timedelta(days=1)


# =========================================================
# MEMBER: CHANGE EXISTING MEMBERSHIP PLAN
# =========================================================

@login_required
def member_change_plan(request, subscription_id):

    if not has_role(request.user, "member"):
        messages.error(
            request,
            "Only members can change membership plans."
        )
        return redirect("dashboard")

    member = get_object_or_404(
        MemberProfile,
        profile__user=request.user,
    )

    today = timezone.localdate()

    current_subscription = get_object_or_404(
        Subscription.objects.select_related("plan"),
        subscription_id=subscription_id,
        member=member,
        status="active",
        end_date__gte=today,
    )

    available_plans = (
        MembershipPlan.objects
        .filter(active=True)
        .exclude(plan_id=current_subscription.plan_id)
        .order_by("price")
    )

    if request.method == "POST":

        selected_plan_id = request.POST.get("plan_id")

        new_plan = MembershipPlan.objects.filter(
            plan_id=selected_plan_id,
            active=True,
        ).first()

        if not new_plan:
            messages.error(
                request,
                "Please select a valid active membership plan."
            )

        elif new_plan.plan_id == current_subscription.plan_id:
            messages.info(
                request,
                "You are already subscribed to this plan."
            )

        else:

            try:
                with transaction.atomic():

                    # Lock and verify the current subscription
                    locked_subscription = get_object_or_404(
                        Subscription.objects.select_for_update(),
                        subscription_id=subscription_id,
                        member=member,
                        status="active",
                        end_date__gte=today,
                    )

                    # Cancel existing active subscriptions
                    Subscription.objects.filter(
                        member=member,
                        status="active",
                        end_date__gte=today,
                    ).update(
                        status="cancelled"
                    )

                    # Start the replacement membership today
                    new_start_date = today

                    new_end_date = calculate_membership_end_date(
                        new_start_date,
                        new_plan.duration_months,
                    )

                    Subscription.objects.create(
                        member=member,
                        plan=new_plan,
                        start_date=new_start_date,
                        end_date=new_end_date,
                        status="active",
                    )

                messages.success(
                    request,
                    f"Your membership has been changed to "
                    f"{new_plan.name} successfully!"
                )

                return redirect("dashboard")

            except Exception:
                messages.error(
                    request,
                    "We could not change your membership. "
                    "Please try again."
                )

    return render(
        request,
        "gym/member_change_plan.html",
        {
            "member": member,
            "current_subscription": current_subscription,
            "plans": available_plans,
        }
    )


# =========================================================
# SIGNUP
# =========================================================


def signup_view(request):

    # Remember the plan selected before signup
    if request.method == "GET" and request.GET.get("next_plan"):

        selected_plan_id = request.GET.get("next_plan")

        if MembershipPlan.objects.filter(
            plan_id=selected_plan_id,
            active=True
        ).exists():
            request.session["selected_plan_id"] = selected_plan_id

    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":

        form = SignupForm(request.POST)

        if form.is_valid():

            user = form.save()

            user_profile = UserProfile.objects.create(
                user=user,
                role="member",
                created_at=timezone.now(),
            )

            MemberProfile.objects.create(
                profile=user_profile,
                phone=form.cleaned_data["phone"],
                date_of_birth=form.cleaned_data["date_of_birth"],
                fitness_goal=form.cleaned_data["fitness_goal"],
                joined_on=date.today(),
            )

            group, _ = Group.objects.get_or_create(
                name="Member"
            )

            user.groups.add(group)

            login(request, user)

            selected_plan_id = request.session.pop(
                "selected_plan_id",
                None
            )

            messages.success(
                request,
                "Your member account has been created successfully!"
            )

            if selected_plan_id and MembershipPlan.objects.filter(
                plan_id=selected_plan_id,
                active=True
            ).exists():

                return redirect(
                    "member_choose_plan",
                    plan_id=selected_plan_id
                )

            return redirect("dashboard")

    else:
        form = SignupForm()

    return render(
        request,
        "gym/form.html",
        {
            "form": form,
            "heading": "Create Member Account",
        },
    )



# =========================================================
# MEMBER: APPLY TO BECOME A TRAINER
# =========================================================

@login_required
def trainer_application_create(request):

    if not has_role(request.user, "member"):

        messages.error(
            request,
            "Only members can submit trainer applications."
        )

        return redirect("dashboard")

    member = get_object_or_404(
        MemberProfile,
        profile__user=request.user,
    )

    # Prevent duplicate pending, in-progress or approved applications
    existing_application = TrainerApplication.objects.filter(
        member=member,
        status__in=["pending", "in_progress", "approved"]
    ).first()

    if existing_application:

        messages.info(
            request,
            "You already have a trainer application. "
            "You cannot submit another application at this time."
        )

        return redirect("dashboard")

    form = TrainerApplicationForm(request.POST or None)

    if form.is_valid():

        application = form.save(commit=False)

        application.member = member
        application.current_stage = "Application Submitted"
        application.status = "pending"
        application.progress_percentage = 0
        application.applied_on = timezone.localdate()

        application.save()

        messages.success(
            request,
            "Your trainer application has been submitted successfully!"
        )

        return redirect("dashboard")

    return render(
        request,
        "gym/trainer_application_form.html",
        {"form": form},
    )


# =========================================================
# MEMBER: EDIT TRAINER APPLICATION
# =========================================================

@login_required
def trainer_application_edit(request, pk):

    if not has_role(request.user, "member"):

        messages.error(
            request,
            "Only members can edit trainer applications."
        )

        return redirect("dashboard")

    member = get_object_or_404(
        MemberProfile,
        profile__user=request.user,
    )

    # Members can edit only their own pending or in-progress applications
    application = get_object_or_404(
        TrainerApplication,
        pk=pk,
        member=member,
        status__in=["pending", "in_progress"],
    )

    if request.method == "POST":

        form = TrainerApplicationForm(
            request.POST,
            instance=application
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Your trainer application has been updated successfully!"
            )

            return redirect("dashboard")

    else:

        form = TrainerApplicationForm(
            instance=application
        )

    return render(
        request,
        "gym/trainer_application_edit.html",
        {
            "form": form,
            "application": application,
        }
    )


# =========================================================
# TRAINER: EDIT OWN PROFILE
# =========================================================

@login_required
def trainer_profile_edit(request):

    if not is_trainer(request.user):

        messages.error(
            request,
            "Only trainers can edit trainer profiles."
        )

        return redirect("dashboard")

    trainer = get_object_or_404(
        TrainerProfile,
        profile__user=request.user,
    )

    if request.method == "POST":

        form = TrainerProfileForm(
            request.POST,
            instance=trainer,
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Your trainer profile has been updated successfully!"
            )

            return redirect("dashboard")

    else:

        form = TrainerProfileForm(
            instance=trainer
        )

    return render(
        request,
        "gym/trainer_profile_edit.html",
        {
            "form": form,
            "trainer": trainer,
        }
    )


# =========================================================
# MEMBER: EDIT OWN PROFILE
# =========================================================

@login_required
def member_profile_edit(request):

    if not has_role(request.user, "member"):

        messages.error(
            request,
            "Only members can edit member profiles."
        )

        return redirect("dashboard")

    member = get_object_or_404(
        MemberProfile,
        profile__user=request.user,
    )

    if request.method == "POST":

        form = MemberProfileForm(
            request.POST,
            instance=member,
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Your member profile has been updated successfully!"
            )

            return redirect("dashboard")

    else:

        form = MemberProfileForm(
            instance=member
        )

    return render(
        request,
        "gym/member_profile_edit.html",
        {
            "form": form,
            "member": member,
        }
    )


# =========================================================
# MEMBER: SELECT A TRAINER
# =========================================================

@login_required
@require_POST
def member_select_trainer(request, trainer_id):

    if not has_role(request.user, "member"):
        messages.error(
            request,
            "Only members can select a trainer."
        )
        return redirect("dashboard")

    member = get_object_or_404(
        MemberProfile,
        profile__user=request.user,
    )

    trainer = get_object_or_404(
        TrainerProfile,
        trainer_id=trainer_id,
    )

    today = timezone.localdate()

    # One selection record per member.
    # This uses the existing WorkoutPlan table to store
    # the member-trainer assignment.
    selection_name = (
        f"Trainer Selection - Member {member.member_id}"
    )

    selection_notes = (
        "Member-selected trainer assignment. "
        "The trainer can create a separate workout programme."
    )

    assignment, created = WorkoutPlan.objects.get_or_create(
        workout_name=selection_name,
        defaults={
            "trainer": trainer,
            "member": member,
            "start_date": today,
            "end_date": today,
            "notes": selection_notes,
        }
    )

    # Prevent a selection record from being changed
    # if it somehow belongs to another member.
    if not created and assignment.member_id != member.member_id:
        messages.error(
            request,
            "Unable to update this trainer selection."
        )
        return redirect("dashboard")

    if not created:

        if assignment.trainer_id == trainer.trainer_id:
            messages.info(
                request,
                "You have already selected this trainer."
            )
            return redirect("dashboard")

        # Change the selected trainer
        assignment.trainer = trainer
        assignment.start_date = today
        assignment.end_date = today
        assignment.notes = selection_notes

        assignment.save(
            update_fields=[
                "trainer",
                "start_date",
                "end_date",
                "notes",
            ]
        )

    messages.success(
        request,
        f"You have successfully selected "
        f"{trainer.profile.user.get_full_name()} "
        f"as your trainer!"
    )

    return redirect("dashboard")


# =========================================================
# HELPER: CALCULATE MEMBERSHIP END DATE
# =========================================================

def calculate_membership_end_date(start_date, months):

    month_index = start_date.month - 1 + months
    year = start_date.year + month_index // 12
    month = month_index % 12 + 1

    day = min(
        start_date.day,
        calendar.monthrange(year, month)[1]
    )

    return date(year, month, day) - timedelta(days=1)


# =========================================================
# MEMBER: CHANGE MEMBERSHIP PLAN ANYTIME
# =========================================================

@login_required
def member_change_plan(request, subscription_id):

    if not has_role(request.user, "member"):
        messages.error(
            request,
            "Only members can change membership plans."
        )
        return redirect("dashboard")

    member = get_object_or_404(
        MemberProfile,
        profile__user=request.user,
    )

    # Retrieve a subscription belonging to this member.
    # Allow plan changes even if the previous membership expired.
    current_subscription = get_object_or_404(
        Subscription.objects.select_related("plan"),
        subscription_id=subscription_id,
        member=member,
    )

    plans = (
        MembershipPlan.objects
        .filter(active=True)
        .exclude(plan_id=current_subscription.plan_id)
        .order_by("price")
    )

    if request.method == "POST":

        selected_plan_id = request.POST.get("plan_id")

        new_plan = MembershipPlan.objects.filter(
            plan_id=selected_plan_id,
            active=True,
        ).first()

        if not new_plan:

            messages.error(
                request,
                "Please select a valid membership plan."
            )

        elif new_plan.plan_id == current_subscription.plan_id:

            messages.info(
                request,
                "You are already subscribed to this plan."
            )

        else:

            today = timezone.localdate()

            new_end_date = calculate_membership_end_date(
                today,
                new_plan.duration_months,
            )

            # Cancel previous active subscriptions and create
            # the replacement subscription as one transaction.
            with transaction.atomic():

                Subscription.objects.select_for_update().filter(
                    member=member,
                    status="active",
                ).update(
                    status="cancelled"
                )

                Subscription.objects.create(
                    member=member,
                    plan=new_plan,
                    start_date=today,
                    end_date=new_end_date,
                    status="active",
                )

            messages.success(
                request,
                f"Your membership has been successfully changed "
                f"to {new_plan.name}!"
            )

            return redirect("dashboard")

    return render(
        request,
        "gym/member_change_plan.html",
        {
            "member": member,
            "current_subscription": current_subscription,
            "plans": plans,
        }
    )


# =========================================================
# DASHBOARD
# ADMIN / TRAINER / MEMBER
# =========================================================

@login_required
def dashboard(request):

    today = timezone.localdate()

    # -----------------------------------------------------
    # ADMIN DASHBOARD
    # -----------------------------------------------------

    if is_admin(request.user):

        return render(
            request,
            "gym/admin_dashboard.html",
            {
                "members": MemberProfile.objects.count(),
                "trainers": TrainerProfile.objects.count(),
                "memberships": Subscription.objects.count(),
                "plans": MembershipPlan.objects.count(),
                "applications": TrainerApplication.objects.count(),
                "workouts": WorkoutPlan.objects.count(),
            },
        )

    # -----------------------------------------------------
    # TRAINER DASHBOARD
    # -----------------------------------------------------

    if is_trainer(request.user):

        trainer = get_object_or_404(
            TrainerProfile,
            profile__user=request.user,
        )

        # Members assigned through trainer selection
        # or through workout plans
        assigned_members = (
            MemberProfile.objects
            .filter(workout_plans__trainer=trainer)
            .select_related("profile__user")
            .distinct()
        )

        attendance_records = Attendance.objects.filter(
                member__in=assigned_members
            ).select_related(
                "member__profile__user"
            ).order_by(
                "-attendance_date"
            )[:10]
        
        # Exclude special trainer-selection records
        # from actual workout listings
        workouts = (
            WorkoutPlan.objects
            .filter(trainer=trainer)
            .exclude(
                workout_name__startswith="Trainer Selection -"
            )
            .select_related("member__profile__user")
            .prefetch_related("workout_exercises__exercise")
        )

        return render(
            request,
            "gym/trainer_dashboard.html",
            {
                "trainer": trainer,
                "assigned_members": assigned_members,
                "workouts": workouts,
                "attendance_records": attendance_records,
            },
        )

    # -----------------------------------------------------
    # MEMBER DASHBOARD
    # -----------------------------------------------------

    profile = get_object_or_404(
        MemberProfile,
        profile__user=request.user,
    )

    # -----------------------------------------------------
    # GET SELECTED TRAINER
    # -----------------------------------------------------

    selection_name = (
        f"Trainer Selection - Member {profile.member_id}"
    )

    selected_assignment = (
        WorkoutPlan.objects
        .filter(
            member=profile,
            workout_name=selection_name,
        )
        .select_related("trainer__profile__user")
        .first()
    )

    selected_trainer = (
        selected_assignment.trainer
        if selected_assignment
        else None
    )

    # -----------------------------------------------------
    # MEMBER DASHBOARD DATA
    # -----------------------------------------------------

    return render(
        request,
        "gym/member_dashboard.html",
        {
            "profile": profile,

            # Current date for membership status checks
            "today": today,

            # Memberships
            "memberships": (
                Subscription.objects
                .filter(member=profile)
                .select_related("plan")
                .order_by("-start_date")
            ),

            # Attendance
            "attendance": (
                Attendance.objects
                .filter(member=profile)
                .order_by("-attendance_date")[:5]
            ),

            # Fitness progress
            "progress_records": (
                ProgressRecord.objects
                .filter(member=profile)
                .order_by("-record_date")[:5]
            ),

            # Trainer applications
            "trainer_applications": (
                TrainerApplication.objects
                .filter(member=profile)
            ),

            # Available trainers
            "trainers": (
                TrainerProfile.objects
                .select_related("profile__user")
                .all()
            ),

            # Member's currently selected trainer
            "selected_trainer": selected_trainer,
        },
    )



# =========================================================
# LOGOUT
# =========================================================

def logout_view(request):

    if request.method == "POST":

        logout(request)

        messages.info(
            request,
            "You have logged out."
        )

    return redirect("home")


# =========================================================
# ADMIN: MEMBER RECORDS
# =========================================================

@user_passes_test(is_admin)
def admin_members(request):

    items = MemberProfile.objects.select_related(
        "profile__user"
    )

    return render(
        request,
        "gym/admin_members.html",
        {"items": items},
    )


# =========================================================
# ADMIN: TRAINER RECORDS
# =========================================================

@user_passes_test(is_admin)
def admin_trainers(request):

    items = TrainerProfile.objects.select_related(
        "profile__user"
    )

    return render(
        request,
        "gym/admin_trainers.html",
        {"items": items},
    )

# =========================================================
# ADMIN: EDIT EXISTING TRAINER
# =========================================================

@login_required
@user_passes_test(is_admin, login_url="login")
def admin_trainer_update(request, pk):

    trainer = get_object_or_404(
        TrainerProfile.objects.select_related(
            "profile__user"
        ),
        pk=pk
    )

    form = AdminTrainerForm(
        request.POST or None,
        instance=trainer
    )

    if request.method == "POST":
        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Trainer details updated successfully."
            )

            return redirect("admin_trainers")

    return render(
        request,
        "gym/admin_trainer_edit.html",
        {
            "form": form,
            "trainer": trainer,
        }
    )


# =========================================================
# ADMIN: TRAINER APPLICATIONS
# =========================================================

@user_passes_test(is_admin)
def admin_applications(request):

    items = TrainerApplication.objects.select_related(
        "member__profile__user"
    )

    return render(
        request,
        "gym/admin_applications.html",
        {"items": items},
    )


# =========================================================
# ADMIN: REVIEW TRAINER APPLICATION
# =========================================================

@login_required
@user_passes_test(is_admin, login_url="login")
def admin_application_review(request, pk):

    application = get_object_or_404(
        TrainerApplication.objects.select_related(
            "member__profile__user"
        ),
        pk=pk
    )

    if request.method == "POST":

        # Prevent an already-reviewed application from being processed again
        if application.status in ["approved", "rejected"]:

            messages.info(
                request,
                "This application has already been reviewed."
            )

            return redirect("admin_applications")

        action = request.POST.get("action")

        remarks = request.POST.get(
            "admin_remarks",
            ""
        ).strip()

        # -------------------------------------------------
        # APPROVE APPLICATION
        # -------------------------------------------------

        if action == "approve":

            specialization = application.specialization.strip()

            certification = (
                application.certification_details or ""
            ).strip()

            experience_years = application.experience_years

            if not specialization or not certification:

                messages.error(
                    request,
                    "The applicant has not provided all required qualification details."
                )

            elif len(certification) > 150:

                messages.error(
                    request,
                    "Certification details exceed the 150-character limit."
                )

            elif experience_years < 0:

                messages.error(
                    request,
                    "Experience cannot be negative."
                )

            else:

                user_profile = application.member.profile

                # Create or update trainer profile
                TrainerProfile.objects.update_or_create(
                    profile=user_profile,
                    defaults={
                        "specialization": specialization,
                        "certification": certification,
                        "experience_years": experience_years,
                    }
                )

                # Change user's role
                user_profile.role = "trainer"

                user_profile.save(
                    update_fields=["role"]
                )

                # Update Django groups
                user = application.member.profile.user

                member_group = Group.objects.filter(
                    name="Member"
                ).first()

                trainer_group, _ = Group.objects.get_or_create(
                    name="Trainer"
                )

                if member_group:
                    user.groups.remove(member_group)

                user.groups.add(trainer_group)

                # Update trainer application
                application.status = "approved"
                application.current_stage = "Approved"
                application.progress_percentage = 100
                application.admin_remarks = remarks

                application.save()

                messages.success(
                    request,
                    "Trainer application approved successfully!"
                )

                return redirect("admin_applications")

        # -------------------------------------------------
        # REJECT APPLICATION
        # -------------------------------------------------

        elif action == "reject":

            application.status = "rejected"
            application.current_stage = "Rejected"
            application.progress_percentage = 0
            application.admin_remarks = remarks

            application.save()

            messages.success(
                request,
                "Trainer application rejected."
            )

            return redirect("admin_applications")

        else:

            messages.error(
                request,
                "Invalid application action."
            )

    return render(
        request,
        "gym/admin_application_review.html",
        {
            "application": application,
        }
    )


# =========================================================
# ADMIN: WORKOUT PLANS
# =========================================================

@login_required
@user_passes_test(is_admin, login_url="login")
def admin_workouts(request):

    items = (
        WorkoutPlan.objects
        .exclude(workout_name__startswith="Trainer Selection -")
        .select_related(
            "trainer__profile__user",
            "member__profile__user",
        )
        .prefetch_related(
            "workout_exercises__exercise"
        )
        .order_by("-start_date")
    )

    return render(
        request,
        "gym/admin_workouts.html",
        {"items": items},
    )

# =========================================================
# ADMIN: CREATE NEW WORKOUT PLAN
# =========================================================

@login_required
@user_passes_test(is_admin, login_url="login")
def admin_workout_create(request):

    form = WorkoutPlanForm(
        request.POST or None
    )

    if request.method == "POST":
        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Workout plan created successfully."
            )

            return redirect("admin_workouts")

    return render(
        request,
        "gym/admin_workout_form.html",
        {
            "form": form,
            "heading": "Create New Workout Plan",
            "button_text": "Create Workout Plan",
        }
    )


# =========================================================
# ADMIN: EDIT EXISTING WORKOUT PLAN
# =========================================================

@login_required
@user_passes_test(is_admin, login_url="login")
def admin_workout_update(request, pk):

    workout = get_object_or_404(
        WorkoutPlan.objects.exclude(
            workout_name__startswith="Trainer Selection -"
        ),
        pk=pk
    )

    form = WorkoutPlanForm(
        request.POST or None,
        instance=workout
    )

    if request.method == "POST":
        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Workout plan updated successfully."
            )

            return redirect("admin_workouts")

    return render(
        request,
        "gym/admin_workout_form.html",
        {
            "form": form,
            "workout": workout,
            "heading": "Edit Workout Plan",
            "button_text": "Save Changes",
        }
    )

# =========================================================
# TRAINER: ONLY THEIR ASSIGNED MEMBERS
# =========================================================

@user_passes_test(is_trainer)
def trainer_members(request):

    trainer = get_object_or_404(
        TrainerProfile,
        profile__user=request.user,
    )

    items = (
        MemberProfile.objects
        .filter(workout_plans__trainer=trainer)
        .select_related("profile__user")
        .distinct()
    )

    return render(
        request,
        "gym/trainer_members.html",
        {"items": items},
    )


# =========================================================
# ADMIN: SUBSCRIPTIONS
# =========================================================

@user_passes_test(is_admin)
def membership_list(request):

    items = Subscription.objects.select_related(
        "member",
        "plan"
    )

    return render(
        request,
        "gym/membership_list.html",
        {"items": items},
    )


@user_passes_test(is_admin)
def membership_create(request):

    form = SubscriptionForm(
        request.POST or None
    )

    if form.is_valid():

        form.save()

        messages.success(
            request,
            "Subscription added."
        )

        return redirect("membership_list")

    return render(
        request,
        "gym/form.html",
        {
            "form": form,
            "heading": "Add Subscription",
        },
    )


@user_passes_test(is_admin)
def membership_update(request, pk):

    item = get_object_or_404(
        Subscription,
        pk=pk
    )

    form = SubscriptionForm(
        request.POST or None,
        instance=item
    )

    if form.is_valid():

        form.save()

        messages.success(
            request,
            "Subscription updated."
        )

        return redirect("membership_list")

    return render(
        request,
        "gym/form.html",
        {
            "form": form,
            "heading": "Update Subscription",
        },
    )


@user_passes_test(is_admin)
def membership_delete(request, pk):

    item = get_object_or_404(
        Subscription,
        pk=pk
    )

    if request.method == "POST":

        item.delete()

        messages.success(
            request,
            "Subscription deleted."
        )

        return redirect("membership_list")

    return render(
        request,
        "gym/confirm_delete.html",
        {"item": item},
    )


# =========================================================
# ADMIN: ATTENDANCE
# =========================================================


@user_passes_test(is_admin)
def attendance_create(request):
    form = AttendanceForm(request.POST or None)

    if request.method == "POST":
        if form.is_valid():
            try:
                form.save()
                messages.success(request, "Attendance recorded successfully.")
                return redirect("dashboard")

            except IntegrityError:
                form.add_error(
                    None,
                    "Attendance has already been recorded for this member on this date."
                )

    return render(
        request,
        "gym/form.html",
        {
            "form": form,
            "heading": "Record Attendance"
        }
    )



# =========================================================
# ADMIN: MEMBERSHIP PLANS
# =========================================================

@user_passes_test(is_admin)
def plans(request):

    items = MembershipPlan.objects.all()

    return render(
        request,
        "gym/plans.html",
        {"items": items},
    )


@user_passes_test(is_admin)
def plan_create(request):

    form = PlanForm(
        request.POST or None
    )

    if form.is_valid():

        form.save()

        messages.success(
            request,
            "Plan added."
        )

        return redirect("plans")

    return render(
        request,
        "gym/form.html",
        {
            "form": form,
            "heading": "Add Plan",
        },
    )


# =========================================================
# PUBLIC PLAN FACILITIES API
# =========================================================

@require_GET
def plan_facilities_api(request, plan_id):

    plan = get_object_or_404(
        MembershipPlan,
        pk=plan_id
    )

    basic_facilities = [
        "Basic Training (No Trainer)",
        "Yoga (Trainer Provided)",
    ]

    advanced_facilities = [
        "Advanced Training (Trainer Provided)",
        "Diet Chart",
        "Yoga",
        "Zumba",
    ]

    premium_facilities = [
        "Personal Trainer (Hybrid Mode)",
        "Diet Chart",
        "Weight Training",
        "Yoga",
        "Zumba",
        "Sauna",
    ]

    if plan_id in [1, 4, 6, 8]:

        facilities = basic_facilities

    elif plan_id in [2, 5, 7, 9]:

        facilities = advanced_facilities

    elif plan_id in [3, 10]:

        facilities = premium_facilities

    else:

        facilities = []

    return JsonResponse({
        "plan": plan.name,
        "facilities": facilities,
    })

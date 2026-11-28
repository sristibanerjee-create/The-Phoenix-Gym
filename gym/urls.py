
from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("signup/", views.signup_view, name="signup"),
    path("login/", views.GymLoginView.as_view(), name="login"),
    path("logout/", views.logout_view, name="logout"),

    # Role-based dashboard
    path("dashboard/", views.dashboard, name="dashboard"),

    # Admin: members and trainers
    path("admin/members/", views.admin_members, name="admin_members"),
    path("admin/trainers/", views.admin_trainers, name="admin_trainers"),
    path(
        "admin/applications/",
        views.admin_applications,
        name="admin_applications",
    ),
    path("admin/workouts/", views.admin_workouts, name="admin_workouts"),

    # Trainer: assigned members
    path(
        "trainer/members/",
        views.trainer_members,
        name="trainer_members",
    ),

    # Admin: subscriptions
    path(
        "admin/memberships/",
        views.membership_list,
        name="membership_list",
    ),
    path(
        "admin/memberships/add/",
        views.membership_create,
        name="membership_create",
    ),
    path(
        "admin/memberships/<int:pk>/edit/",
        views.membership_update,
        name="membership_update",
    ),
    path(
        "admin/memberships/<int:pk>/delete/",
        views.membership_delete,
        name="membership_delete",
    ),

    # Admin: attendance
    path(
        "admin/attendance/add/",
        views.attendance_create,
        name="attendance_create",
    ),

    # Admin: plans
    path("admin/plans/", views.plans, name="plans"),
    path("admin/plans/add/", views.plan_create, name="plan_create"),

    # Plan facilities API
    path(
        "api/plans/<int:plan_id>/facilities/",
        views.plan_facilities_api,
        name="plan_facilities_api",
    ),

    path(
        "admin/applications/<int:pk>/review/",
        views.admin_application_review,
        name="admin_application_review"
    ),

    # Member: apply to become a trainer
    path(
        "trainer/apply/",
        views.trainer_application_create,
        name="trainer_application_create",
    ),


    # Member: Edit trainer application
    path(
        "trainer/application/<int:pk>/edit/",
        views.trainer_application_edit,
        name="trainer_application_edit",
    ),

    path(
        "trainer/profile/edit/",
        views.trainer_profile_edit,
        name="trainer_profile_edit",
    ),

    path(
        "member/profile/edit/",
        views.member_profile_edit,
        name="member_profile_edit",
    ),

    path(
        "membership/choose/<int:plan_id>/",
        views.member_choose_plan,
        name="member_choose_plan",
    ),

    #MEMBER: Change subscription plan
    path(
        "membership/change/<int:subscription_id>/",
        views.member_change_plan,
        name="member_change_plan",
    ),

    #SELECTING TRAINER
    path(
        "member/select-trainer/<int:trainer_id>/",
        views.member_select_trainer,
        name="member_select_trainer",
    ),
    # ADMIN: EDIT TRAINER
    path(
        "admin/trainers/<int:pk>/edit/",
        views.admin_trainer_update,
        name="admin_trainer_update",
    ),

    # ADMIN: CREATE WORKOUT
    path(
        "admin/workouts/add/",
        views.admin_workout_create,
        name="admin_workout_create",
    ),

    # ADMIN: EDIT WORKOUT
    path(
        "admin/workouts/<int:pk>/edit/",
        views.admin_workout_update,
        name="admin_workout_update",
    ),
]

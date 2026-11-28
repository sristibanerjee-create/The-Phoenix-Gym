
from django.db import models
from django.contrib.auth.models import User


# 1. USER PROFILE
class UserProfile(models.Model):
    profile_id = models.AutoField(primary_key=True)

    user = models.OneToOneField(
        User,
        on_delete=models.DO_NOTHING,
        db_column="user_id",
        related_name="gym_profile"
    )

    role = models.CharField(
        max_length=10,
        choices=[
            ("admin", "Admin"),
            ("trainer", "Trainer"),
            ("member", "Member"),
        ],
        default="member"
    )

    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = "gym_userprofile"

    def __str__(self):
        return self.user.username


# 2. MEMBER PROFILE
class MemberProfile(models.Model):
    member_id = models.AutoField(primary_key=True)

    profile = models.OneToOneField(
        UserProfile,
        on_delete=models.DO_NOTHING,
        db_column="profile_id",
        related_name="member_details"
    )

    phone = models.CharField(max_length=15, unique=True)
    date_of_birth = models.DateField()
    fitness_goal = models.CharField(max_length=100)
    wants_to_be_trainer = models.BooleanField(default=False)
    joined_on = models.DateField()

    class Meta:
        managed = False
        db_table = "gym_memberprofile"

    def __str__(self):
        return str(self.member_id)


# 3. TRAINER PROFILE
class TrainerProfile(models.Model):
    trainer_id = models.AutoField(primary_key=True)

    profile = models.OneToOneField(
        UserProfile,
        on_delete=models.DO_NOTHING,
        db_column="profile_id",
        related_name="trainer_details"
    )

    specialization = models.CharField(max_length=100)
    certification = models.CharField(max_length=150)
    experience_years = models.IntegerField(default=0)

    class Meta:
        managed = False
        db_table = "gym_trainerprofile"

    def __str__(self):
        return str(self.trainer_id)


# 4. MEMBERSHIP PLAN
class MembershipPlan(models.Model):
    plan_id = models.AutoField(primary_key=True)

    name = models.CharField(
        max_length=100,
        unique=True,
        db_column="plan_name"
    )

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    duration_months = models.IntegerField(default=1)

    description = models.CharField(
        max_length=255,
        null=True,
        blank=True
    )

    active = models.BooleanField(
        default=True,
        db_column="is_active"
    )

    class Meta:
        managed = False
        db_table = "gym_membershipplan"

    def __str__(self):
        return self.name


# 5. SUBSCRIPTION
class Subscription(models.Model):
    subscription_id = models.AutoField(primary_key=True)

    member = models.ForeignKey(
        MemberProfile,
        on_delete=models.DO_NOTHING,
        db_column="member_id",
        related_name="subscriptions"
    )

    plan = models.ForeignKey(
        MembershipPlan,
        on_delete=models.DO_NOTHING,
        db_column="plan_id",
        related_name="subscriptions"
    )

    start_date = models.DateField()
    end_date = models.DateField()

    status = models.CharField(
        max_length=10,
        choices=[
            ("active", "Active"),
            ("expired", "Expired"),
            ("cancelled", "Cancelled"),
        ],
        default="active"
    )

    class Meta:
        managed = False
        db_table = "gym_subscription"

    def __str__(self):
        return str(self.subscription_id)


# 6. ATTENDANCE
class Attendance(models.Model):
    attendance_id = models.AutoField(primary_key=True)

    member = models.ForeignKey(
        MemberProfile,
        on_delete=models.DO_NOTHING,
        db_column="member_id",
        related_name="attendance_records"
    )

    attendance_date = models.DateField()

    status = models.CharField(
        max_length=7,
        choices=[
            ("present", "Present"),
            ("absent", "Absent"),
            ("late", "Late"),
        ],
        default="present"
    )

    class Meta:
        managed = False
        db_table = "gym_attendance"

    def __str__(self):
        return str(self.attendance_id)


# 7. PROGRESS RECORD
class ProgressRecord(models.Model):
    progress_id = models.AutoField(primary_key=True)

    member = models.ForeignKey(
        MemberProfile,
        on_delete=models.DO_NOTHING,
        db_column="member_id",
        related_name="progress_records"
    )

    record_date = models.DateField()
    weight = models.DecimalField(max_digits=5, decimal_places=2)

    body_fat = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True
    )

    remarks = models.CharField(
        max_length=255,
        null=True,
        blank=True
    )

    class Meta:
        managed = False
        db_table = "gym_progressrecord"

    def __str__(self):
        return str(self.progress_id)


# 8. TRAINER APPLICATION
class TrainerApplication(models.Model):
    specialization = models.CharField(max_length=100, default="")
    experience_years = models.IntegerField(default=0)
    application_id = models.AutoField(primary_key=True)

    member = models.ForeignKey(
        MemberProfile,
        on_delete=models.DO_NOTHING,
        db_column="member_id",
        related_name="trainer_applications"
    )

    current_stage = models.CharField(
        max_length=100,
        default="Application Submitted"
    )

    status = models.CharField(
        max_length=12,
        choices=[
            ("pending", "Pending"),
            ("in_progress", "In Progress"),
            ("approved", "Approved"),
            ("rejected", "Rejected"),
        ],
        default="pending"
    )

    progress_percentage = models.IntegerField(default=0)

    certification_details = models.CharField(
        max_length=255,
        null=True,
        blank=True
    )

    admin_remarks = models.CharField(
        max_length=255,
        null=True,
        blank=True
    )

    applied_on = models.DateField()

    class Meta:
        managed = False
        db_table = "gym_trainerapplication"

    def __str__(self):
        return str(self.application_id)


# 9. WORKOUT PLAN
class WorkoutPlan(models.Model):
    workout_id = models.AutoField(primary_key=True)

    trainer = models.ForeignKey(
        TrainerProfile,
        on_delete=models.DO_NOTHING,
        db_column="trainer_id",
        related_name="workout_plans"
    )

    member = models.ForeignKey(
        MemberProfile,
        on_delete=models.DO_NOTHING,
        db_column="member_id",
        related_name="workout_plans"
    )

    workout_name = models.CharField(max_length=100, unique=True)
    start_date = models.DateField()
    end_date = models.DateField()

    notes = models.CharField(
        max_length=255,
        null=True,
        blank=True
    )

    exercises = models.ManyToManyField(
        "Exercise",
        through="WorkoutExercise",
        related_name="workout_plans"
    )

    class Meta:
        managed = False
        db_table = "gym_workoutplan"

    def __str__(self):
        return self.workout_name


# 10. EXERCISE
class Exercise(models.Model):
    exercise_id = models.AutoField(primary_key=True)

    exercise_name = models.CharField(max_length=100, unique=True)
    muscle_group = models.CharField(max_length=100)

    difficulty = models.CharField(
        max_length=12,
        choices=[
            ("beginner", "Beginner"),
            ("intermediate", "Intermediate"),
            ("advanced", "Advanced"),
        ]
    )

    class Meta:
        managed = False
        db_table = "gym_exercise"

    def __str__(self):
        return self.exercise_name


# 11. WORKOUT EXERCISE (JUNCTION TABLE)
class WorkoutExercise(models.Model):
    workout_exercise_id = models.AutoField(primary_key=True)

    workout = models.ForeignKey(
        WorkoutPlan,
        on_delete=models.DO_NOTHING,
        db_column="workout_id",
        related_name="workout_exercises"
    )

    exercise = models.ForeignKey(
        Exercise,
        on_delete=models.DO_NOTHING,
        db_column="exercise_id",
        related_name="workout_exercises"
    )

    sets = models.IntegerField(default=3)
    repetitions = models.IntegerField(default=10)

    class Meta:
        managed = False
        db_table = "gym_workoutexercise"

    def __str__(self):
        return str(self.workout_exercise_id)

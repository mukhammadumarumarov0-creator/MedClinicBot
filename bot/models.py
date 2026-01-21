from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.exceptions import ValidationError


# ----------------- Direction -----------------
class MedDirection(models.Model):
    title = models.CharField(max_length=200)

    def __str__(self):
        return self.title


# ----------------- Doctor -----------------
class Doctor(models.Model):
    name = models.CharField(max_length=200)
    direction = models.ForeignKey(
        MedDirection,
        on_delete=models.CASCADE,
        related_name="doctors"
    )
    photo_url = models.CharField(max_length=500, null=True, blank=True)
    bio = models.TextField(null=True, blank=True)
    phone = models.CharField(max_length=20, null=True, blank=True)

    def __str__(self):
        return f"{self.name} ({self.direction.title})"


# ----------------- Question -----------------
class Question(models.Model):
    direction = models.ForeignKey(
        MedDirection,
        on_delete=models.CASCADE,
        related_name="questions"
    )
    text = models.CharField(max_length=300)
    order = models.PositiveIntegerField()

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.text


# ----------------- Question Option -----------------
class QuestionOption(models.Model):
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name="options"
    )
    text = models.CharField(max_length=200)

    def __str__(self):
        return self.text


# ----------------- Custom User -----------------
class User(AbstractUser):
    chat_id = models.BigIntegerField(unique=True,null=True,blank=True)
    full_name = models.CharField(max_length=200, null=True, blank=True)
    age = models.PositiveIntegerField(null=True, blank=True)
    region = models.CharField(max_length=100, null=True, blank=True)
    phone = models.CharField(max_length=20, null=True, blank=True)
    additional = models.TextField(null=True,blank=True)

    def save(self, *args, **kwargs):
        if not self.username:
            self.username = f"tg_{self.chat_id}"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.full_name or str(self.chat_id)


# ----------------- User Application (ENG MUHIM) -----------------
class UserApplication(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    direction = models.ForeignKey(MedDirection, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    is_finished = models.BooleanField(default=False)
    current_question_order = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ("user", "direction")

    def __str__(self):
        return f"{self.user} → {self.direction}"


# ----------------- User Answers -----------------
class UserAnswer(models.Model):
    application = models.ForeignKey(UserApplication,on_delete=models.CASCADE,related_name="answers")
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    option = models.ForeignKey(QuestionOption, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.application} | {self.question}"



class DirectionPost(models.Model):
    direction = models.ForeignKey(
        "MedDirection",
        on_delete=models.CASCADE,
        related_name="posts"
    )
    video_url = models.URLField(max_length=500, null=True, blank=True)
    img_url = models.URLField(max_length=500, null=True, blank=True)  # rasm uchun
    text = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.direction.title} — post #{self.id}"

    def clean(self):
        # Agar img bor bo'lsa video bo'lishi mumkin emas
        if self.img_url and self.video_url:
            raise ValidationError("Postda rasm bo‘lsa video bo‘la olmaydi, va aksincha.")

    def save(self, *args, **kwargs):
        self.clean()  # save qilishdan oldin tekshirish
        super().save(*args, **kwargs)


    
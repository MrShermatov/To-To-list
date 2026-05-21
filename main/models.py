from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


# ==================== CATEGORY MODEL ====================
class Category(models.Model):
    """
    Kategoriya modeli - vazifalarni guruhlash uchun
    Masalan: Ish, Shaxsiy, O'qish
    """
    name = models.CharField(max_length=100, verbose_name="Nomi")
    color = models.CharField(max_length=7, default='#3B82F6', verbose_name="Rangi")
    icon = models.CharField(max_length=50, blank=True, null=True, verbose_name="Ikonka")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='categories')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Kategoriya"
        verbose_name_plural = "Kategoriyalar"
        ordering = ['name']

    def __str__(self):
        return self.name

    def task_count(self):
        """Bu kategoriyaga tegishli vazifalar soni"""
        return self.tasks.count()

    def completed_task_count(self):
        """Bajarilgan vazifalar soni"""
        return self.tasks.filter(is_completed=True).count()


# ==================== TASK MODEL ====================
class Task(models.Model):
    """
    Asosiy vazifa modeli
    """
    PRIORITY_CHOICES = [
        ('low', 'Past'),
        ('medium', "O'rta"),
        ('high', 'Yuqori'),
    ]

    REPEAT_CHOICES = [
        ('none', 'Takrorlanmaydi'),
        ('daily', 'Har kuni'),
        ('weekly', 'Har hafta'),
        ('monthly', 'Har oy'),
    ]

    title = models.CharField(max_length=200, verbose_name="Sarlavha")
    description = models.TextField(blank=True, null=True, verbose_name="Tavsif")
    is_completed = models.BooleanField(default=False, verbose_name="Bajarildi")
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium', verbose_name="Muhimlik")
    due_date = models.DateField(blank=True, null=True, verbose_name="Muddat")
    due_time = models.TimeField(blank=True, null=True, verbose_name="Vaqt")
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='tasks',
                                 verbose_name="Kategoriya")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tasks')

    # Takrorlanuvchi vazifalar uchun
    repeat = models.CharField(max_length=10, choices=REPEAT_CHOICES, default='none', verbose_name="Takrorlash")

    # Tartib uchun (Drag & Drop)
    order = models.PositiveIntegerField(default=0, verbose_name="Tartib")

    # Vaqt belgilari
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(blank=True, null=True, verbose_name="Bajarilgan vaqti")

    class Meta:
        verbose_name = "Vazifa"
        verbose_name_plural = "Vazifalar"
        ordering = ['order', '-created_at']

    def __str__(self):
        return self.title

    def subtask_count(self):
        """Kichik vazifalar soni"""
        return self.subtasks.count()

    def completed_subtask_count(self):
        """Bajarilgan kichik vazifalar soni"""
        return self.subtasks.filter(is_completed=True).count()

    def progress_percentage(self):
        """Bajarilish foizi (subtask'lar asosida)"""
        total = self.subtask_count()
        if total == 0:
            return 100 if self.is_completed else 0
        completed = self.completed_subtask_count()
        return int((completed / total) * 100)


# ==================== SUBTASK MODEL ====================
class SubTask(models.Model):
    """
    Kichik vazifa modeli - har bir Task ichida bo'lishi mumkin
    """
    title = models.CharField(max_length=200, verbose_name="Sarlavha")
    is_completed = models.BooleanField(default=False, verbose_name="Bajarildi")
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='subtasks')
    order = models.PositiveIntegerField(default=0, verbose_name="Tartib")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Kichik vazifa"
        verbose_name_plural = "Kichik vazifalar"
        ordering = ['order', 'created_at']

    def __str__(self):
        return self.title


# ==================== PROFILE MODEL ====================
class Profile(models.Model):
    """
    Foydalanuvchi profili - qo'shimcha ma'lumotlar
    """
    THEME_CHOICES = [
        ('light', 'Yorug'),
        ('dark', 'Qorong\'i'),
        ('system', 'Tizim'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True, verbose_name="Rasm")
    phone = models.CharField(max_length=20, blank=True, null=True, verbose_name="Telefon")
    bio = models.TextField(max_length=500, blank=True, null=True, verbose_name="Bio")

    # Sozlamalar
    theme = models.CharField(max_length=10, choices=THEME_CHOICES, default='light', verbose_name="Tema")
    email_notifications = models.BooleanField(default=True, verbose_name="Email bildirishnomalar")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Profil"
        verbose_name_plural = "Profillar"

    def __str__(self):
        return f"{self.user.username} profili"


# Signal: User yaratilganda avtomatik Profile yaratish
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Yangi foydalanuvchi yaratilganda avtomatik profil yaratadi"""
    if created:
        Profile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """Foydalanuvchi saqlanganida profilni ham saqlaydi"""
    if hasattr(instance, 'profile'):
        instance.profile.save()


# ==================== REMINDER MODEL ====================
class Reminder(models.Model):
    """
    Eslatma modeli - vazifa uchun eslatma yuborish
    """
    REMINDER_TYPE_CHOICES = [
        ('email', 'Email'),
        ('browser', 'Brauzer'),
    ]

    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='reminders')
    remind_at = models.DateTimeField(verbose_name="Eslatish vaqti")
    reminder_type = models.CharField(max_length=10, choices=REMINDER_TYPE_CHOICES, default='email')
    is_sent = models.BooleanField(default=False, verbose_name="Yuborildi")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Eslatma"
        verbose_name_plural = "Eslatmalar"
        ordering = ['remind_at']

    def __str__(self):
        return f"Eslatma: {self.task.title}"


# ==================== ACTIVITY LOG MODEL ====================
class ActivityLog(models.Model):
    """
    Faoliyat tarixi - foydalanuvchi harakatlari
    """
    ACTION_CHOICES = [
        ('create', 'Yaratildi'),
        ('update', 'Yangilandi'),
        ('delete', "O'chirildi"),
        ('complete', 'Bajarildi'),
        ('uncomplete', 'Qayta ochildi'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activities')
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    task_title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Faoliyat"
        verbose_name_plural = "Faoliyatlar"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username}: {self.action} - {self.task_title}"
import csv
import json
from datetime import datetime, timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Q, Count
from django.utils import timezone

from .models import Task, Category, SubTask, Profile, Reminder, ActivityLog
from .forms import (
    TaskForm, CategoryForm, SubTaskForm, RegisterForm,
    ProfileForm, UserUpdateForm, ReminderForm, SearchForm
)


# ==================== HELPER FUNCTIONS ====================

def log_activity(user, action, task_title, description=None):
    """Faoliyat tarixiga yozish"""
    ActivityLog.objects.create(
        user=user,
        action=action,
        task_title=task_title,
        description=description
    )


# ==================== AUTH VIEWS ====================

def login_view(request):
    """Tizimga kirish"""
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f'Xush kelibsiz, {user.username}!')
            # Oldingi sahifaga qaytish
            next_url = request.GET.get('next', 'home')
            return redirect(next_url)
        else:
            messages.error(request, 'Login yoki parol xato!')

    return render(request, 'auth/login.html')


def logout_view(request):
    """Tizimdan chiqish"""
    logout(request)
    messages.success(request, 'Tizimdan chiqdingiz.')
    return redirect('home')


def register(request):
    """Ro'yxatdan o'tish"""
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Ro'yxatdan o'tdingiz!")
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'auth/register.html', {'form': form})


# ==================== HOME & DASHBOARD ====================

def home(request):
    """Bosh sahifa"""
    if request.user.is_authenticated:
        tasks = Task.objects.filter(user=request.user)
        categories = Category.objects.filter(user=request.user)
        task_form = TaskForm()
        task_form.fields['category'].queryset = categories

        # Filtrlash
        category_id = request.GET.get('category')
        status = request.GET.get('status')
        priority = request.GET.get('priority')

        if category_id:
            tasks = tasks.filter(category_id=category_id)
        if status == 'completed':
            tasks = tasks.filter(is_completed=True)
        elif status == 'pending':
            tasks = tasks.filter(is_completed=False)
        if priority:
            tasks = tasks.filter(priority=priority)

        # Statistika
        total_tasks = Task.objects.filter(user=request.user).count()
        completed_tasks = Task.objects.filter(user=request.user, is_completed=True).count()
        pending_tasks = total_tasks - completed_tasks

        context = {
            'tasks': tasks,
            'categories': categories,
            'task_form': task_form,
            'total_tasks': total_tasks,
            'completed_tasks': completed_tasks,
            'pending_tasks': pending_tasks,
        }
    else:
        context = {}

    return render(request, 'main/home.html', context)


@login_required
def dashboard(request):
    """Dashboard - statistika sahifasi"""
    today = timezone.now().date()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)

    # Asosiy statistika
    total_tasks = Task.objects.filter(user=request.user).count()
    completed_tasks = Task.objects.filter(user=request.user, is_completed=True).count()
    pending_tasks = total_tasks - completed_tasks

    # Bugun qo'shilgan
    today_tasks = Task.objects.filter(user=request.user, created_at__date=today).count()

    # Muddati o'tgan vazifalar
    overdue_tasks = Task.objects.filter(
        user=request.user,
        is_completed=False,
        due_date__lt=today
    ).count()

    # Bugun muddati tugaydigan
    due_today = Task.objects.filter(
        user=request.user,
        is_completed=False,
        due_date=today
    ).count()

    # Kategoriya bo'yicha statistika
    category_stats = Category.objects.filter(user=request.user).annotate(
        task_count=Count('tasks'),
        completed_count=Count('tasks', filter=Q(tasks__is_completed=True))
    )

    # Haftalik statistika (har bir kun uchun)
    weekly_stats = []
    for i in range(7):
        day = today - timedelta(days=i)
        count = Task.objects.filter(
            user=request.user,
            is_completed=True,
            completed_at__date=day
        ).count()
        weekly_stats.append({
            'day': day.strftime('%a'),
            'date': day,
            'count': count
        })
    weekly_stats.reverse()

    # Muhimlik bo'yicha
    priority_stats = {
        'high': Task.objects.filter(user=request.user, priority='high', is_completed=False).count(),
        'medium': Task.objects.filter(user=request.user, priority='medium', is_completed=False).count(),
        'low': Task.objects.filter(user=request.user, priority='low', is_completed=False).count(),
    }

    # So'nggi faoliyatlar
    recent_activities = ActivityLog.objects.filter(user=request.user)[:10]

    context = {
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'pending_tasks': pending_tasks,
        'today_tasks': today_tasks,
        'overdue_tasks': overdue_tasks,
        'due_today': due_today,
        'category_stats': category_stats,
        'weekly_stats': weekly_stats,
        'priority_stats': priority_stats,
        'recent_activities': recent_activities,
        'completion_rate': int((completed_tasks / total_tasks * 100) if total_tasks > 0 else 0),
    }
    return render(request, 'main/dashboard.html', context)


# ==================== TASK CRUD ====================

@login_required
def task_create(request):
    """Yangi vazifa yaratish"""
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            log_activity(request.user, 'create', task.title)
            messages.success(request, 'Vazifa yaratildi!')
    return redirect('home')


@login_required
def task_detail(request, pk):
    """Vazifa tafsilotlari"""
    task = get_object_or_404(Task, pk=pk, user=request.user)
    subtask_form = SubTaskForm()
    reminder_form = ReminderForm()

    context = {
        'task': task,
        'subtask_form': subtask_form,
        'reminder_form': reminder_form,
    }
    return render(request, 'main/task_detail.html', context)


@login_required
def task_update(request, pk):
    """Vazifani yangilash"""
    task = get_object_or_404(Task, pk=pk, user=request.user)
    categories = Category.objects.filter(user=request.user)

    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            log_activity(request.user, 'update', task.title)
            messages.success(request, 'Vazifa yangilandi!')
            return redirect('home')
    else:
        form = TaskForm(instance=task)

    form.fields['category'].queryset = categories
    return render(request, 'main/task_update.html', {'form': form, 'task': task})


@login_required
def task_delete(request, pk):
    """Vazifani o'chirish"""
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == 'POST':
        title = task.title
        task.delete()
        log_activity(request.user, 'delete', title)
        messages.success(request, "Vazifa o'chirildi!")
    return redirect('home')


@login_required
def task_toggle(request, pk):
    """Vazifa holatini almashtirish"""
    task = get_object_or_404(Task, pk=pk, user=request.user)
    task.is_completed = not task.is_completed

    if task.is_completed:
        task.completed_at = timezone.now()
        log_activity(request.user, 'complete', task.title)

        # Takrorlanuvchi vazifa bo'lsa, yangi vazifa yaratish
        if task.repeat != 'none':
            new_due_date = None
            if task.due_date:
                if task.repeat == 'daily':
                    new_due_date = task.due_date + timedelta(days=1)
                elif task.repeat == 'weekly':
                    new_due_date = task.due_date + timedelta(weeks=1)
                elif task.repeat == 'monthly':
                    new_due_date = task.due_date + timedelta(days=30)

            Task.objects.create(
                title=task.title,
                description=task.description,
                priority=task.priority,
                due_date=new_due_date,
                due_time=task.due_time,
                category=task.category,
                user=task.user,
                repeat=task.repeat,
            )
            messages.info(request, 'Takrorlanuvchi vazifa yaratildi!')
    else:
        task.completed_at = None
        log_activity(request.user, 'uncomplete', task.title)

    task.save()
    return redirect('home')


# ==================== SUBTASK ====================

@login_required
def subtask_create(request, task_pk):
    """Kichik vazifa qo'shish"""
    task = get_object_or_404(Task, pk=task_pk, user=request.user)

    if request.method == 'POST':
        form = SubTaskForm(request.POST)
        if form.is_valid():
            subtask = form.save(commit=False)
            subtask.task = task
            subtask.save()
            messages.success(request, 'Kichik vazifa qo\'shildi!')

    return redirect('task_detail', pk=task_pk)


@login_required
def subtask_toggle(request, pk):
    """Kichik vazifa holatini almashtirish"""
    subtask = get_object_or_404(SubTask, pk=pk, task__user=request.user)
    subtask.is_completed = not subtask.is_completed
    subtask.save()

    # AJAX so'rovi bo'lsa JSON qaytarish
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'is_completed': subtask.is_completed,
            'progress': subtask.task.progress_percentage()
        })

    return redirect('task_detail', pk=subtask.task.pk)


@login_required
def subtask_delete(request, pk):
    """Kichik vazifani o'chirish"""
    subtask = get_object_or_404(SubTask, pk=pk, task__user=request.user)
    task_pk = subtask.task.pk
    subtask.delete()
    messages.success(request, "Kichik vazifa o'chirildi!")
    return redirect('task_detail', pk=task_pk)


# ==================== CATEGORY CRUD ====================

@login_required
def category_list(request):
    """Kategoriyalar ro'yxati"""
    categories = Category.objects.filter(user=request.user).annotate(
        task_count=Count('tasks'),
        completed_count=Count('tasks', filter=Q(tasks__is_completed=True))
    )
    form = CategoryForm()
    return render(request, 'main/category_list.html', {
        'categories': categories,
        'form': form
    })


@login_required
def category_create(request):
    """Kategoriya yaratish"""
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save(commit=False)
            category.user = request.user
            category.save()
            messages.success(request, 'Kategoriya yaratildi!')
    return redirect('category_list')


@login_required
def category_update(request, pk):
    """Kategoriyani yangilash"""
    category = get_object_or_404(Category, pk=pk, user=request.user)

    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, 'Kategoriya yangilandi!')
            return redirect('category_list')
    else:
        form = CategoryForm(instance=category)

    return render(request, 'main/category_update.html', {'form': form, 'category': category})


@login_required
def category_delete(request, pk):
    """Kategoriyani o'chirish"""
    category = get_object_or_404(Category, pk=pk, user=request.user)
    if request.method == 'POST':
        category.delete()
        messages.success(request, "Kategoriya o'chirildi!")
    return redirect('category_list')


# ==================== SEARCH ====================

@login_required
def search(request):
    """Qidiruv sahifasi"""
    form = SearchForm(user=request.user, data=request.GET)
    tasks = Task.objects.filter(user=request.user)

    if form.is_valid():
        query = form.cleaned_data.get('query')
        category = form.cleaned_data.get('category')
        priority = form.cleaned_data.get('priority')
        status = form.cleaned_data.get('status')
        date_from = form.cleaned_data.get('date_from')
        date_to = form.cleaned_data.get('date_to')

        if query:
            tasks = tasks.filter(
                Q(title__icontains=query) | Q(description__icontains=query)
            )
        if category:
            tasks = tasks.filter(category=category)
        if priority:
            tasks = tasks.filter(priority=priority)
        if status == 'completed':
            tasks = tasks.filter(is_completed=True)
        elif status == 'pending':
            tasks = tasks.filter(is_completed=False)
        if date_from:
            tasks = tasks.filter(due_date__gte=date_from)
        if date_to:
            tasks = tasks.filter(due_date__lte=date_to)

    context = {
        'form': form,
        'tasks': tasks,
        'result_count': tasks.count(),
    }
    return render(request, 'main/search.html', context)


# ==================== DRAG & DROP ====================

@login_required
@require_POST
def task_reorder(request):
    """Vazifalar tartibini o'zgartirish (AJAX)"""
    try:
        data = json.loads(request.body)
        task_ids = data.get('task_ids', [])

        for index, task_id in enumerate(task_ids):
            Task.objects.filter(pk=task_id, user=request.user).update(order=index)

        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})


# ==================== PROFILE ====================

@login_required
def profile(request):
    """Profil sahifasi"""
    # So'nggi faoliyatlar
    recent_activities = ActivityLog.objects.filter(user=request.user)[:5]

    # Statistika
    total_tasks = Task.objects.filter(user=request.user).count()
    completed_tasks = Task.objects.filter(user=request.user, is_completed=True).count()

    context = {
        'recent_activities': recent_activities,
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
    }
    return render(request, 'main/profile.html', context)


@login_required
def profile_edit(request):
    """Profilni tahrirlash"""
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileForm(request.POST, request.FILES, instance=request.user.profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Profil yangilandi!')
            return redirect('profile')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileForm(instance=request.user.profile)

    context = {
        'user_form': user_form,
        'profile_form': profile_form,
    }
    return render(request, 'main/profile_edit.html', context)


@login_required
def password_change(request):
    """Parolni o'zgartirish"""
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Parol o\'zgartirildi!')
            return redirect('profile')
    else:
        form = PasswordChangeForm(request.user)

    # CSS class qo'shish
    for field in form.fields.values():
        field.widget.attrs.update({'class': 'form-input'})

    return render(request, 'main/password_change.html', {'form': form})


# ==================== REMINDER ====================

@login_required
def reminder_create(request, task_pk):
    """Eslatma yaratish"""
    task = get_object_or_404(Task, pk=task_pk, user=request.user)

    if request.method == 'POST':
        form = ReminderForm(request.POST)
        if form.is_valid():
            reminder = form.save(commit=False)
            reminder.task = task
            reminder.save()
            messages.success(request, 'Eslatma qo\'shildi!')

    return redirect('task_detail', pk=task_pk)


@login_required
def reminder_delete(request, pk):
    """Eslatmani o'chirish"""
    reminder = get_object_or_404(Reminder, pk=pk, task__user=request.user)
    task_pk = reminder.task.pk
    reminder.delete()
    messages.success(request, "Eslatma o'chirildi!")
    return redirect('task_detail', pk=task_pk)


# ==================== EXPORT ====================

@login_required
def export_csv(request):
    """Vazifalarni CSV formatida eksport qilish"""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="vazifalar.csv"'
    response.write('\ufeff'.encode('utf8'))  # UTF-8 BOM for Excel

    writer = csv.writer(response)
    writer.writerow(['Sarlavha', 'Tavsif', 'Muhimlik', 'Kategoriya', 'Muddat', 'Holat', 'Yaratilgan'])

    tasks = Task.objects.filter(user=request.user)
    for task in tasks:
        writer.writerow([
            task.title,
            task.description or '',
            task.get_priority_display(),
            task.category.name if task.category else '',
            task.due_date or '',
            'Bajarildi' if task.is_completed else 'Bajarilmagan',
            task.created_at.strftime('%Y-%m-%d %H:%M'),
        ])

    return response


@login_required
def export_pdf(request):
    """Vazifalarni PDF formatida eksport qilish"""
    # PDF uchun reportlab kutubxonasi kerak
    # pip install reportlab
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
        from reportlab.lib.styles import getSampleStyleSheet
        from io import BytesIO

        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        elements = []

        styles = getSampleStyleSheet()
        elements.append(Paragraph('Vazifalar Ro\'yxati', styles['Title']))

        # Jadval ma'lumotlari
        data = [['Sarlavha', 'Muhimlik', 'Muddat', 'Holat']]
        tasks = Task.objects.filter(user=request.user)

        for task in tasks:
            data.append([
                task.title[:30],
                task.get_priority_display(),
                str(task.due_date) if task.due_date else '-',
                'Bajarildi' if task.is_completed else 'Kutilmoqda',
            ])

        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))

        elements.append(table)
        doc.build(elements)

        buffer.seek(0)
        response = HttpResponse(buffer, content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="vazifalar.pdf"'
        return response

    except ImportError:
        messages.error(request, 'PDF eksport uchun reportlab kutubxonasi kerak!')
        return redirect('home')


# ==================== THEME ====================

@login_required
def toggle_theme(request):
    """Tema almashtirish"""
    profile = request.user.profile

    if profile.theme == 'light':
        profile.theme = 'dark'
    else:
        profile.theme = 'light'

    profile.save()

    # AJAX so'rovi bo'lsa
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'theme': profile.theme})

    return redirect(request.META.get('HTTP_REFERER', 'home'))


# ==================== STATISTICS ====================

@login_required
def statistics(request):
    """Batafsil statistika sahifasi"""
    return redirect('dashboard')
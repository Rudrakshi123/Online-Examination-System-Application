from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from django.core.paginator import Paginator
from django.contrib.auth import get_user_model
from .models import Subject, Question, ExamSession, EmployeeAnswer
from .forms import QuestionForm
import random

User = get_user_model()

def is_staff_user(user):
    return user.is_authenticated and user.is_staff

@login_required
@user_passes_test(is_staff_user, login_url='exam:employee_dashboard')
def appadmin_dashboard(request):
    total_subjects = Subject.objects.count()
    total_questions = Question.objects.count()
    total_employees = User.objects.filter(is_staff=False).count()
    total_exams = ExamSession.objects.filter(is_completed=True).count()
    recent_exams = ExamSession.objects.filter(is_completed=True).order_by('-end_time')[:5]

    stats = [
        ('Total Subjects', 'book', total_subjects, 'primary'),
        ('Total Questions', 'question-circle', total_questions, 'success'),
        ('Total Employees', 'users', total_employees, 'info'),
        ('Completed Exams', 'clipboard-check', total_exams, 'warning'),
    ]

    quick_actions = [
        ('exam:add_question', 'plus-circle', 'Add New Question', 'Create questions for exams', 'primary'),
        ('exam:manage_questions', 'edit', 'Manage Questions', 'Edit and organize questions', 'success'),
        ('exam:view_results', 'chart-bar', 'View Results', 'Analyze employee performance', 'info'),
    ]

    context = {
        'stats': stats,
        'quick_actions': quick_actions,
        'recent_exams': recent_exams,
    }
    return render(request, 'appadmin/dashboard.html', context)



@login_required
@user_passes_test(is_staff_user, login_url='exam:employee_dashboard')
def manage_questions(request):
    question_list = Question.objects.order_by('-created_at')
    paginator = Paginator(question_list, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'appadmin/manage_questions.html', {'page_obj': page_obj})


@login_required
@user_passes_test(is_staff_user, login_url='exam:employee_dashboard')
def add_question(request):
    question_id = request.GET.get('id')
    question = get_object_or_404(Question, id=question_id) if question_id else None
    form = QuestionForm(request.POST or None, instance=question)

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, f"Question {'updated' if question else 'added'} successfully!")
        return redirect('exam:manage_questions')

    return render(request, 'appadmin/add_question.html', {'form': form, 'question': question})


@login_required
@user_passes_test(is_staff_user, login_url='exam:employee_dashboard')
def delete_question(request, question_id):
    question = get_object_or_404(Question, id=question_id)
    question.delete()
    messages.success(request, 'Question deleted successfully!')
    return redirect('exam:manage_questions')


@login_required
@user_passes_test(is_staff_user, login_url='exam:employee_dashboard')
def view_results(request):
    qs = ExamSession.objects.filter(is_completed=True).order_by('-end_time')
    subjects = Subject.objects.all()

    subject_id = request.GET.get('subject')
    if subject_id:
        qs = qs.filter(subject_id=subject_id)

    paginator = Paginator(qs, 15)
    page_obj = paginator.get_page(request.GET.get('page'))

    context = {
        'page_obj': page_obj,
        'subjects': subjects,
        'selected_subject': subject_id,
    }
    return render(request, 'appadmin/view_results.html', context)


@login_required
def employee_dashboard(request):
    # Fetch all exam sessions for the current employee
    sessions = ExamSession.objects.filter(employee=request.user).order_by('-start_time')

    # Subject IDs of exams completed by employee
    completed_subject_ids = sessions.filter(is_completed=True).values_list('subject_id', flat=True)

    # Available subjects excluding completed ones
    available_subjects = Subject.objects.exclude(id__in=completed_subject_ids)

    context = {
        'exam_sessions': sessions,
        'available_subjects': available_subjects,
    }

    return render(request, 'employee/dashboard.html', context)


@login_required
def select_exam(request, subject_id):
    subject = get_object_or_404(Subject, id=subject_id)

    # Restrict admin/staff users from taking exams
    if is_staff_user(request.user):
        messages.error(request, 'Admins cannot take exams.')
        return redirect('exam:appadmin_dashboard')

    # Check if user already completed this exam
    if ExamSession.objects.filter(employee=request.user, subject=subject, is_completed=True).exists():
        messages.warning(request, f'You have already completed the {subject.name} exam.')
        return redirect('exam:employee_dashboard')

    # Verify enough questions available
    question_count = Question.objects.filter(subject=subject).count()
    if question_count < subject.total_questions:
        messages.error(request, f'Not enough questions available for {subject.name}. Required: {subject.total_questions}, Found: {question_count}')
        return redirect('exam:employee_dashboard')

    if request.method == 'POST':
        session, created = ExamSession.objects.get_or_create(
            employee=request.user,
            subject=subject,
            defaults={'start_time': timezone.now()}
        )
        if not session.start_time:
            session.start_time = timezone.now()
            session.save()
        return redirect('exam:take_exam', session_id=session.id)

    return render(request, 'employee/select_exam.html', {'subject': subject})


@login_required
def take_exam(request, session_id):
    session = get_object_or_404(ExamSession, id=session_id, employee=request.user)

    if session.is_completed:
        messages.info(request, 'This exam session has already been completed.')
        return redirect('exam:employee_dashboard')

    if not session.start_time:
        session.start_time = timezone.now()
        session.save()

    elapsed = timezone.now() - session.start_time
    total_seconds = session.subject.duration_minutes * 60
    if elapsed.total_seconds() > total_seconds:
        return submit_exam(request, session_id)

    answered_ids = session.answers.values_list('question_id', flat=True)
    if answered_ids:
        questions = Question.objects.filter(id__in=answered_ids)
    else:
        all_questions = list(Question.objects.filter(subject=session.subject))
        random.seed(session.id)
        questions = random.sample(all_questions, session.subject.total_questions)

    remaining_seconds = max(0, total_seconds - int(elapsed.total_seconds()))
    return render(request, 'employee/exam.html', {
        'exam_session': session,
        'questions': questions,
        'remaining_seconds': remaining_seconds
    })


@login_required
def submit_exam(request, session_id):
    exam_session = get_object_or_404(ExamSession, id=session_id, employee=request.user)

    if exam_session.is_completed:
        messages.info(request, 'This exam session has already been completed.')
        return redirect('exam:employee_dashboard')

    exam_session.end_time = timezone.now()
    exam_session.is_completed = True

    total_marks = 0
    obtained_marks = 0

    # Remove any old answers before saving new ones (optional, depending on your logic)
    exam_session.answers.all().delete()

    for question in Question.objects.filter(subject=exam_session.subject):
        selected = request.POST.get(f"question_{question.id}")
        if selected in ['A', 'B', 'C', 'D']:
            EmployeeAnswer.objects.create(
                exam_session=exam_session,
                question=question,
                selected_answer=selected
            )
            total_marks += question.marks
            if selected == question.correct_answer:
                obtained_marks += question.marks

    exam_session.total_marks = total_marks
    exam_session.obtained_marks = obtained_marks
    exam_session.percentage = (obtained_marks / total_marks) * 100 if total_marks > 0 else 0.0
    exam_session.save()

    return redirect('exam:view_result', session_id=exam_session.id)


@login_required
def view_result(request, session_id):
    session = get_object_or_404(ExamSession, id=session_id, employee=request.user)

    if not session.is_completed:
        messages.error(request, 'Exam not completed yet.')
        return redirect('exam:employee_dashboard')

    answers = session.answers.select_related('question')
    passed = session.percentage >= session.subject.passing_marks

    incorrect_answers = session.total_marks - session.obtained_marks

    context = {
        'exam_session': session,
        'answers': answers,
        'passed': passed,
        'incorrect_answers': incorrect_answers,
    }
    return render(request, 'employee/results.html', context)


@login_required
def get_exam_time(request, session_id):
    session = get_object_or_404(ExamSession, id=session_id, employee=request.user)
    elapsed = timezone.now() - session.start_time
    total_seconds = session.subject.duration_minutes * 60
    remaining = max(0, total_seconds - int(elapsed.total_seconds()))
    return JsonResponse({'remaining_seconds': remaining, 'expired': remaining <= 0})

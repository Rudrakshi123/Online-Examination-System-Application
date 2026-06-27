from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import RegisterForm
from exam_app.models import Subject
from django.contrib.auth.forms import AuthenticationForm





def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            # IMPORTANT: Make sure your form.save() sets the password properly (i.e., calls set_password)
            user = form.save()
            password = form.cleaned_data.get('password1')  # Assuming your RegisterForm has password1 field
            if password:
                user.set_password(password)
            user.save()
            messages.success(request, 'Registration successful. Please log in.')
            return redirect('general:login')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = RegisterForm()
    return render(request, 'general/register.html', {'form': form})






          

def login_view(request):
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        login(request, user)
        if getattr(user, 'is_admin', False):
            return redirect('exam:appadmin_dashboard')
        else:
            return redirect('exam:employee_dashboard')
    else:
        if request.method == 'POST':
            messages.error(request, "Invalid credentials.")
    return render(request, 'general/login.html', {'form': form})



def logout_view(request):
    logout(request)
    messages.info(request, "Logged out successfully.")
    return redirect('general:login')


@login_required
def profile_redirect(request):
    # """
    # Redirect logged-in users to the proper dashboard based on their role.
    # """
    if getattr(request.user, 'is_staff', False):
      return redirect('exam:appadmin_dashboard')

    return redirect('exam:employee_dashboard')




def home(request):
    if request.user.is_authenticated:
        # Redirect to profile_redirect URL for logged in users
        return redirect('general:profile_redirect')  # Adjust namespace if needed

    # For unauthenticated users showing the landing/home page
    subjects = Subject.objects.all()
    steps = [
        {'step': 1, 'title': 'Register', 'desc': 'Create your account with enrollment details', 'color': 'primary'},
        {'step': 2, 'title': 'Choose Technology', 'desc': 'Select a subject to test', 'color': 'success'},
        {'step': 3, 'title': 'Take Exam', 'desc': 'Attempt the timed assessment', 'color': 'info'},
        {'step': 4, 'title': 'View Results', 'desc': 'Receive instant feedback and score', 'color': 'warning'},
    ]
    return render(request, 'general/home.html', {'subjects': subjects, 'steps': steps})

     


def appadmin_login(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if user.is_staff:
                login(request, user)
                return redirect('exam:appadmin/dashboard')  # Adjust URL name as needed
            else:
                messages.error(request, "You are not authorized as an admin.")
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()

    return render(request, "general/appadmin_login.html", {"form": form})

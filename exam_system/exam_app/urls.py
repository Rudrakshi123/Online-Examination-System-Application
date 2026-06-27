from django.urls import path
from . import views

app_name = 'exam'

urlpatterns = [

    # path('appadmin-dashboard/', views.appadmin_dashboard, name='appadmin_dashboard'),
    
         # Appadmin URLs
    path('appadmin/dashboard/', views.appadmin_dashboard, name='appadmin_dashboard'),
    path('appadmin/questions/', views.manage_questions, name='manage_questions'),
    path('appadmin/add-question/', views.add_question, name='add_question'),
    path('appadmin/delete-question/<int:question_id>/', views.delete_question, name='delete_question'),
    path('appadmin/results/', views.view_results, name='view_results'),

    path('employee-dashboard/', views.employee_dashboard, name='employee_dashboard'),
    path('take-exam/<int:session_id>/', views.take_exam, name='take_exam'),
    path('result/<int:session_id>/', views.view_result, name='view_result'),
    path('api/exam-time/<int:session_id>/', views.get_exam_time, name='get_exam_time'),
    path('submit-exam/<int:session_id>/', views.submit_exam, name='submit_exam'),
    path('select-exam/<int:subject_id>/', views.select_exam, name='select_exam'),
]

    # path('questions/', views.manage_questions, name='manage_questions'),
    # path('question/delete/<int:question_id>/', views.delete_question, name='delete_question'),
    # path('results/', views.view_results, name='view_results'),




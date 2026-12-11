from django.urls import path
from . import views

urlpatterns = [
    # Primary REST endpoints for question papers
    path("question-papers/", views.question_papers_api, name="question_papers"),
    path("question-papers/<int:pk>/", views.question_paper_detail_api, name="question_paper_detail"),

    # Direct action endpoints matching function names
    path("get-question-papers/", views.get_question_papers, name="get_question_papers"),
    path("post-question-paper/", views.post_question_paper, name="post_question_paper"),

    # Syllabus REST endpoints
    path("syllabus/", views.syllabus_api, name="syllabus_api"),
    path("syllabus/<int:pk>/", views.syllabus_detail_api, name="syllabus_detail_api"),
    path("get-syllabus/", views.get_syllabus_data, name="get_syllabus"),
    path("post-syllabus/", views.post_syllabus_data, name="post_syllabus"),

    # Helper endpoints for frontend dropdowns & filters
    path("patterns/", views.get_patterns, name="get_patterns"),
    
    
    path("branches/", views.get_branches, name="get_branches"), 
]

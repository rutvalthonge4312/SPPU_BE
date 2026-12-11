from django.db.models import Q
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .models import Branch, Pattern, QuestionPaper, SyllabusData
from .serializers import (
    BranchSerializer,
    PatternSerializer,
    QuestionPaperSerializer,
    SyllabusDataSerializer,
)


def _extract_param(request, *keys):
    """
    Helper to extract a parameter value by checking query_params first,
    then falling back to request.data (if JSON body was sent).
    """
    for key in keys:
        val = request.query_params.get(key)
        if val is not None and str(val).strip() != "":
            return str(val).strip()

    if isinstance(request.data, dict):
        for key in keys:
            val = request.data.get(key)
            if val is not None and str(val).strip() != "":
                return str(val).strip()

    return None


# ---------------------------------------------------------------------
# Question Papers logic
# ---------------------------------------------------------------------

def _get_question_papers_queryset(request):
    """
    Builds the filtered queryset for question papers based on parameters:
    - year / year_of_study: e.g. 'SE', 'TE', 'FE', 'BE'
    - semester: e.g. 'Semester 1', 'Sem 1', '1'
    - branch / branch_id: e.g. 1, 2 or 'Computer Engineering', 'COMP'
    - pattern / syllabus / pattern_id: e.g. 1 or '2019 Pattern', '2019'
    - subject / title: e.g. 'Data Structures'
    - exam_year / exam: e.g. '2024', 'May 2024'
    - search / q: general search across title, subject, branch, pattern, year, semester
    """
    queryset = QuestionPaper.objects.select_related("pattern", "branch").all()

    # 1. Filter by Year / Year of Study (e.g. 'SE', 'TE', 'FE', 'BE')
    year = _extract_param(request, "year_of_study", "year")
    if year:
        queryset = queryset.filter(Q(year__iexact=year) | Q(year__icontains=year))

    # 2. Filter by Semester (e.g. 'Semester 1', 'Sem 1', '1')
    semester = _extract_param(request, "semester", "sem")
    if semester:
        queryset = queryset.filter(
            Q(semester__iexact=semester) | Q(semester__icontains=semester)
        )

    # 3. Filter by Branch (ID, code, or branch name)
    branch = _extract_param(request, "branch_id", "branch")
    if branch:
        if branch.isdigit() and Branch.objects.filter(id=int(branch)).exists():
            queryset = queryset.filter(branch_id=int(branch))
        else:
            queryset = queryset.filter(
                Q(branch__name__icontains=branch) | Q(branch__code__iexact=branch)
            )

    # 4. Filter by Pattern / Syllabus (ID or pattern name)
    pattern = _extract_param(request, "pattern_id", "pattern", "syllabus")
    if pattern:
        if pattern.isdigit() and Pattern.objects.filter(id=int(pattern)).exists():
            queryset = queryset.filter(pattern_id=int(pattern))
        else:
            queryset = queryset.filter(pattern__name__icontains=pattern)

    # 5. Filter by Subject / Title
    subject = _extract_param(request, "subject", "title")
    if subject:
        queryset = queryset.filter(
            Q(title__icontains=subject) | Q(subject__icontains=subject)
        )

    # 6. Filter by Exam Year / Session (e.g. '2024', 'May 2024')
    exam_year = _extract_param(request, "exam_year", "exam")
    if exam_year:
        queryset = queryset.filter(exam_year__icontains=exam_year)

    # 7. General Search query (q or search)
    search = _extract_param(request, "search", "q")
    if search:
        queryset = queryset.filter(
            Q(title__icontains=search)
            | Q(subject__icontains=search)
            | Q(branch__name__icontains=search)
            | Q(branch__code__icontains=search)
            | Q(pattern__name__icontains=search)
            | Q(year__icontains=search)
            | Q(semester__icontains=search)
            | Q(exam_year__icontains=search)
        )

    return queryset


def _handle_get_papers(request):

    branch_code = request.GET.get("branch_code")
    year = request.GET.get("year")
    semester = request.GET.get("semester")

    print(f"Received parameters: branch_code={branch_code}, year={year}, semester={semester}")
    if not branch_code or not year or not semester:
        return Response(
            {
                "success": False,
                "message": "branch_code, year and semester are required."
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    # Filter question papers
    queryset = QuestionPaper.objects.filter(
        branch__code__iexact=branch_code,
        year__iexact=year,
        semester__iexact=semester
    ).select_related(
        "branch",
        "pattern"
    )

    serializer = QuestionPaperSerializer(
        queryset,
        many=True,
        context={"request": request}
    )

    return Response(
        {
            "success": True,
            "message": "Question papers fetched successfully.",
            "total_records": queryset.count(),
            "data": serializer.data
        },
        status=status.HTTP_200_OK
    )


def _handle_post_paper(request):
    is_bulk = isinstance(request.data, list)
    serializer = QuestionPaperSerializer(data=request.data, many=is_bulk)
    if serializer.is_valid():
        paper_instance = serializer.save()
        response_serializer = QuestionPaperSerializer(paper_instance, many=is_bulk)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET"])
@permission_classes([AllowAny])
def get_question_papers(request):
    """
    GET: Retrieve question papers with optional filtering by:
    - year / year_of_study (e.g. ?year=SE)
    - semester (e.g. ?semester=Semester 1)
    - branch (e.g. ?branch=Computer or ?branch=1)
    - pattern / syllabus (e.g. ?pattern=2019 or ?pattern=1)
    - subject / title (e.g. ?subject=Data Structures)
    - exam_year / exam (e.g. ?exam=May 2024)
    - search / q (e.g. ?search=Algorithms)
    """
    return _handle_get_papers(request)


@api_view(["POST"])
@permission_classes([AllowAny])
def post_question_paper(request):
    """
    POST: Create one or multiple question papers.
    """
    return _handle_post_paper(request)


@api_view(["GET", "POST"])
@permission_classes([AllowAny])
def question_papers_api(request):
    """
    Combined REST endpoint for Question Papers:
    - GET /api/question-papers/ -> List/filter question papers
    - POST /api/question-papers/ -> Create a new question paper
    """
    if request.method == "GET":
        print("Handling GET request for question papers")
        return _handle_get_papers(request)
    elif request.method == "POST":
        return _handle_post_paper(request)


@api_view(["GET", "PUT", "PATCH", "DELETE"])
@permission_classes([AllowAny])
def question_paper_detail_api(request, pk):
    """
    GET, PUT, PATCH, DELETE operations on a single question paper by ID.
    """
    try:
        paper = QuestionPaper.objects.select_related("pattern", "branch").get(pk=pk)
    except QuestionPaper.DoesNotExist:
        return Response(
            {"detail": f"Question paper with ID {pk} not found."},
            status=status.HTTP_404_NOT_FOUND,
        )

    if request.method == "GET":
        serializer = QuestionPaperSerializer(paper)
        return Response(serializer.data, status=status.HTTP_200_OK)

    elif request.method in ["PUT", "PATCH"]:
        serializer = QuestionPaperSerializer(
            paper,
            data=request.data,
            partial=(request.method == "PATCH"),
        )
        if serializer.is_valid():
            updated_paper = serializer.save()
            return Response(
                QuestionPaperSerializer(updated_paper).data,
                status=status.HTTP_200_OK,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == "DELETE":
        paper.delete()
        return Response(
            {"detail": "Question paper deleted successfully."},
            status=status.HTTP_204_NO_CONTENT,
        )


# ---------------------------------------------------------------------
# Syllabus logic
# ---------------------------------------------------------------------

def _get_syllabus_queryset(request):
    """
    Builds the filtered queryset for syllabus data:
    - year: e.g. 'FE', 'SE', 'TE', 'BE'
    - pattern: e.g. '2019', '2024' or pattern ID
    - branch: e.g. branch ID, code ('COMP', 'IT'), or branch name
    - search / q: matches name, description, branch name, pattern name
    """
    queryset = SyllabusData.objects.select_related("pattern", "branch").filter(is_active=True)

    # 1. Year filter
    year = _extract_param(request, "year")
    if year:
        queryset = queryset.filter(year__iexact=year)

    # 2. Pattern filter
    pattern = _extract_param(request, "pattern", "pattern_id")
    if pattern:
        if pattern.isdigit() and Pattern.objects.filter(id=int(pattern)).exists():
            queryset = queryset.filter(pattern_id=int(pattern))
        else:
            queryset = queryset.filter(pattern__name__icontains=pattern)

    # 3. Branch filter (include branch=None for FE / common syllabus)
    branch = _extract_param(request, "branch", "branch_id")
    if branch:
        if branch.isdigit() and Branch.objects.filter(id=int(branch)).exists():
            queryset = queryset.filter(Q(branch_id=int(branch)) | Q(branch__isnull=True))
        else:
            queryset = queryset.filter(
                Q(branch__name__icontains=branch)
                | Q(branch__code__iexact=branch)
                | Q(branch__isnull=True)
            )

    # 4. Search query
    search = _extract_param(request, "search", "q")
    if search:
        queryset = queryset.filter(
            Q(name__icontains=search)
            | Q(description__icontains=search)
            | Q(branch__name__icontains=search)
            | Q(pattern__name__icontains=search)
            | Q(year__icontains=search)
        )

    return queryset


def _handle_get_syllabus(request):
    queryset = _get_syllabus_queryset(request)
    serializer = SyllabusDataSerializer(queryset, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)

def _handle_get_syllabus_by_pattern(request):
    queryset = _get_syllabus_queryset(request)
    serializer = SyllabusDataSerializer(queryset, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


def _handle_post_syllabus(request):
    is_bulk = isinstance(request.data, list)
    serializer = SyllabusDataSerializer(data=request.data, many=is_bulk)
    if serializer.is_valid():
        instance = serializer.save()
        return Response(
            SyllabusDataSerializer(instance, many=is_bulk).data,
            status=status.HTTP_201_CREATED,
        )
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET"])
@permission_classes([AllowAny])
def get_syllabus_data(request):
    """
    GET /api/syllabus/ or /api/get-syllabus/
    Retrieve syllabus records filtered by:
    - year (e.g. ?year=SE)
    - pattern (e.g. ?pattern=2019 or ?pattern=2024)
    - branch (e.g. ?branch=Computer or ?branch=1)
    - search / q
    """
    return _handle_get_syllabus(request)


@api_view(["POST"])
@permission_classes([AllowAny])
def post_syllabus_data(request):
    """
    POST /api/post-syllabus/
    Create a new syllabus record.
    """
    return _handle_post_syllabus(request)


@api_view(["GET", "POST"])
@permission_classes([AllowAny])
def syllabus_api(request):
    """
    Combined REST endpoint for Syllabus:
    - GET /api/syllabus/ -> List/filter syllabus data
    - POST /api/syllabus/ -> Create new syllabus data
    """
    if request.method == "GET":
        return _handle_get_syllabus(request)
    elif request.method == "POST":
        return _handle_post_syllabus(request)



@api_view(["GET", "PUT", "PATCH", "DELETE"])
@permission_classes([AllowAny])
def syllabus_detail_api(request, pk):
    """
    GET, PUT, PATCH, DELETE operations on a single syllabus record by ID.
    """
    try:
        syllabus = SyllabusData.objects.select_related("pattern", "branch").get(pk=pk)
    except SyllabusData.DoesNotExist:
        return Response(
            {"detail": f"Syllabus with ID {pk} not found."},
            status=status.HTTP_404_NOT_FOUND,
        )

    if request.method == "GET":
        return Response(SyllabusDataSerializer(syllabus).data, status=status.HTTP_200_OK)

    elif request.method in ["PUT", "PATCH"]:
        serializer = SyllabusDataSerializer(
            syllabus,
            data=request.data,
            partial=(request.method == "PATCH"),
        )
        if serializer.is_valid():
            updated = serializer.save()
            return Response(SyllabusDataSerializer(updated).data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == "DELETE":
        syllabus.delete()
        return Response(
            {"detail": "Syllabus deleted successfully."},
            status=status.HTTP_204_NO_CONTENT,
        )


# ---------------------------------------------------------------------
# Helper endpoints for frontend dropdowns & filters
# ---------------------------------------------------------------------

@api_view(["GET"])
@permission_classes([AllowAny])
def get_patterns(request):
    """
    GET: Retrieve list of available patterns (e.g. 2019 Pattern, 2024 Pattern)
    """
    patterns = Pattern.objects.filter(is_active=True)
    serializer = PatternSerializer(patterns, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(["GET"])
@permission_classes([AllowAny])
def get_branches(request):
    """
    GET: Retrieve list of available engineering branches
    """
    branches = Branch.objects.all()
    serializer = BranchSerializer(branches, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(["POST"])
def get_question_papers(request):

    branch_code = request.data.get("branch_code")
    year = request.data.get("year")
    semester = request.data.get("semester")

    # Validate required fields
    if not branch_code or not year or not semester:
        return Response({
            "success": False,
            "message": "branch_code, year and semester are required."
        }, status=status.HTTP_400_BAD_REQUEST)

    # Check whether branch exists
    if not Branch.objects.filter(
        code__iexact=branch_code,
        is_active=True
    ).exists():

        return Response({
            "success": False,
            "message": "Invalid branch code."
        }, status=status.HTTP_404_NOT_FOUND)

    # Filter question papers
    papers = QuestionPaper.objects.filter(
        branch__code__iexact=branch_code,
        year__iexact=year,
        semester__iexact=semester
    ).select_related(
        "branch",
        "pattern"
    )

    serializer = QuestionPaperSerializer(
        papers,
        many=True,
        context={"request": request}
    )

    return Response({
        "success": True,
        "message": "Question papers fetched successfully.",
        "total_records": papers.count(),
        "data": serializer.data
    }, status=status.HTTP_200_OK)

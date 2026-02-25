from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from .models import Student


def _parse_year(value, fallback):
    try:
        return int(value)
    except (TypeError, ValueError):
        return fallback


@login_required
def dashboard(request):
    total_students = Student.objects.count()
    total_courses = Student.objects.values("course").distinct().count()
    students_per_year = (
        Student.objects.values("year")
        .annotate(total=Count("id"))
        .order_by("year")
    )
    return render(
        request,
        "dashboard.html",
        {
            "total_students": total_students,
            "total_courses": total_courses,
            "students_per_year": students_per_year,
        },
    )


@login_required
def student_list(request):
    query = request.GET.get("q", "").strip()
    selected_year = request.GET.get("year", "").strip()
    selected_course = request.GET.get("course", "").strip()

    students_qs = Student.objects.all().order_by("-created_at")

    if query:
        students_qs = students_qs.filter(
            Q(name__icontains=query)
            | Q(email__icontains=query)
            | Q(course__icontains=query)
        )
    if selected_year:
        students_qs = students_qs.filter(year=selected_year)
    if selected_course:
        students_qs = students_qs.filter(course=selected_course)

    paginator = Paginator(students_qs, 5)
    page_obj = paginator.get_page(request.GET.get("page"))

    years = Student.objects.values_list("year", flat=True).distinct().order_by("year")
    courses = Student.objects.values_list("course", flat=True).distinct().order_by("course")

    return render(
        request,
        "student_list.html",
        {
            "students": page_obj,
            "page_obj": page_obj,
            "q": query,
            "years": years,
            "courses": courses,
            "selected_year": selected_year,
            "selected_course": selected_course,
        },
    )


@login_required
def student_create(request):
    if request.method == "POST":
        Student.objects.create(
            name=request.POST.get("name", "").strip(),
            email=request.POST.get("email", "").strip(),
            course=request.POST.get("course", "").strip(),
            year=_parse_year(request.POST.get("year"), 1),
        )
        return redirect("student_list")
    return render(request, "student_form.html", {"title": "Add Student", "student": None})


@login_required
def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == "POST":
        student.name = request.POST.get("name", "").strip()
        student.email = request.POST.get("email", "").strip()
        student.course = request.POST.get("course", "").strip()
        student.year = _parse_year(request.POST.get("year"), student.year)
        student.save()
        return redirect("student_list")
    return render(
        request, "student_form.html", {"title": "Update Student", "student": student}
    )


@login_required
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == "POST":
        student.delete()
    return redirect("student_list")

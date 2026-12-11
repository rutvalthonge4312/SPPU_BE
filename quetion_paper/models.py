from django.db import models


class Pattern(models.Model):
    name = models.CharField(
        max_length=100,
        unique=True
    )
    is_active = models.BooleanField(default=True)
    created_by = models.CharField(
        max_length=150,
        blank=True,
        null=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_by = models.CharField(
        max_length=150,
        blank=True,
        null=True
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Branch(models.Model):
    name = models.CharField(
        max_length=150,
        unique=True
    )
    code = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="Short branch code (e.g. COMP, IT, MECH)"
    )
    is_active = models.BooleanField(default=True)
    icon = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        help_text="Branch emoji icon (e.g. 💻, 🤖, ⚙️)"
    )
    created_by = models.CharField(
        max_length=150,
        blank=True,
        null=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_by = models.CharField(
        max_length=150,
        blank=True,
        null=True
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Branches"

    def __str__(self):
        return self.name


class QuestionPaper(models.Model):
    title = models.CharField(
        max_length=200,
        help_text="Paper title or subject name"
    )
    subject = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        help_text="Subject name (e.g. Data Structures and Algorithms)"
    )
    link = models.URLField(
        max_length=500,
        blank=True,
        null=True,
        help_text="External URL / drive link for the paper"
    )
    file = models.FileField(
        upload_to="question_papers_pdfs/",
        blank=True,
        null=True,
        help_text="Uploaded question paper PDF"
    )
    pattern = models.ForeignKey(
        Pattern,
        on_delete=models.CASCADE,
        related_name="question_papers"
    )
    branch = models.ForeignKey(
        Branch,
        on_delete=models.CASCADE,
        related_name="question_papers"
    )
    year = models.CharField(
        max_length=50,
        help_text="Year of study (e.g. FE, SE, TE, BE)"
    )
    semester = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="Semester (e.g. Semester 1, Semester 2, Sem 3)"
    )
    exam_year = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="Exam session/year (e.g. 2024, May 2024, Dec 2023)"
    )
    exam_type = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="Exam type (e.g. In-Sem, End-Sem, Regular, Backlog)"
    )
    uploaded_by = models.CharField(
        max_length=150,
        blank=True,
        null=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["title"]

    def __str__(self):
        return f"{self.title} - {self.pattern.name} ({self.year})"

    def save(self, *args, **kwargs):
        # Auto-sync title and subject if either is missing
        if not self.subject and self.title:
            self.subject = self.title
        elif not self.title and self.subject:
            self.title = self.subject
        super().save(*args, **kwargs)

    @property
    def download_url(self):
        """Returns the uploaded file URL if present, otherwise external link."""
        if self.file:
            try:
                return self.file.url
            except Exception:
                pass
        return self.link


class SyllabusData(models.Model):
    YEAR_CHOICES = [
        ("FE", "First Year"),
        ("SE", "Second Year"),
        ("TE", "Third Year"),
        ("BE", "Final Year"),
    ]

    name = models.CharField(
        max_length=200,
        help_text="Syllabus title (e.g. Computer Engineering, For All Branches)"
    )
    year = models.CharField(
        max_length=2,
        choices=YEAR_CHOICES,
        help_text="Academic year (FE, SE, TE, BE)"
    )
    branch = models.ForeignKey(
        Branch,
        on_delete=models.CASCADE,
        related_name="syllabus_data",
        blank=True,
        null=True,
        help_text="Leave blank for all branches (e.g. FE)"
    )
    pattern = models.ForeignKey(
        Pattern,
        on_delete=models.CASCADE,
        related_name="syllabus_data"
    )
    description = models.TextField(
        blank=True,
        null=True
    )
    pdf_url = models.URLField(
        max_length=1000,
        blank=True,
        null=True,
        help_text="External syllabus PDF URL"
    )
    file = models.FileField(
        upload_to="syllabus_pdfs/",
        blank=True,
        null=True,
        help_text="Uploaded syllabus PDF file"
    )
    is_active = models.BooleanField(default=True)
    created_by = models.CharField(
        max_length=150,
        blank=True,
        null=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_by = models.CharField(
        max_length=150,
        blank=True,
        null=True
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["year", "name"]
        verbose_name = "Syllabus Data"
        verbose_name_plural = "Syllabus Data"
        constraints = [
            models.UniqueConstraint(
                fields=["year", "branch", "pattern"],
                name="unique_syllabus_year_branch_pattern"
            )
        ]

    def __str__(self):
        branch_name = self.branch.name if self.branch else "All Branches"
        return f"{self.name} ({branch_name}) - {self.year} - {self.pattern.name}"

    @property
    def download_url(self):
        if self.file:
            try:
                return self.file.url
            except Exception:
                pass
        return self.pdf_url

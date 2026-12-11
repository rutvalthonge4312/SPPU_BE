from rest_framework import serializers
from .models import Branch, Pattern, QuestionPaper, SyllabusData


class PatternSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pattern
        fields = [
            "id",
            "name",
            "is_active",
            "created_by",
            "created_at",
            "updated_by",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class BranchSerializer(serializers.ModelSerializer):
    class Meta:
        model = Branch
        fields = [
            "id",
            "name",
            "code",
            "is_active",
            "created_by",
            "created_at",
            "updated_by",
            "updated_at",
            "icon",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class QuestionPaperSerializer(serializers.ModelSerializer):
    # Display related object details in API responses
    pattern_details = PatternSerializer(
        source="pattern",
        read_only=True
    )

    branch_details = BranchSerializer(
        source="branch",
        read_only=True
    )

    # Accept foreign key IDs when creating or updating records
    pattern = serializers.PrimaryKeyRelatedField(
        queryset=Pattern.objects.all()
    )

    branch = serializers.PrimaryKeyRelatedField(
        queryset=Branch.objects.all()
    )

    # 'syllabus' alias for 'link' for backward compatibility
    syllabus = serializers.CharField(
        source="link",
        read_only=True,
        required=False
    )

    download_url = serializers.CharField(
        read_only=True
    )

    def to_internal_value(self, data):
        data = data.copy() if hasattr(data, "copy") else dict(data)

        # Allow 'syllabus' or 'pdf' input key as an alias for 'link'
        if "syllabus" in data and not data.get("link"):
            data["link"] = data.get("syllabus")
        elif "pdf" in data and not data.get("link"):
            data["link"] = data.get("pdf")

        # Sync title and subject if only one is passed
        if "subject" in data and not data.get("title"):
            data["title"] = data.get("subject")
        elif "title" in data and not data.get("subject"):
            data["subject"] = data.get("title")

        # Map 'exam' to 'exam_year' if passed
        if "exam" in data and not data.get("exam_year"):
            data["exam_year"] = data.get("exam")

        # Allow passing pattern by name (e.g. '2019 Pattern' or '2019') or ID
        if "pattern" in data:
            pattern_val = data["pattern"]
            if isinstance(pattern_val, str):
                cleaned = pattern_val.strip()
                if cleaned.isdigit():
                    if not Pattern.objects.filter(id=int(cleaned)).exists():
                        pattern_obj = Pattern.objects.filter(name__icontains=cleaned).first()
                        if pattern_obj:
                            data["pattern"] = pattern_obj.id
                else:
                    pattern_obj = (
                        Pattern.objects.filter(name__iexact=cleaned).first()
                        or Pattern.objects.filter(name__icontains=cleaned).first()
                    )
                    if pattern_obj:
                        data["pattern"] = pattern_obj.id

        # Allow passing branch by name (e.g. 'Computer Engineering' or 'Computer') or ID
        if "branch" in data:
            branch_val = data["branch"]
            if isinstance(branch_val, str):
                cleaned = branch_val.strip()
                if cleaned.isdigit():
                    if not Branch.objects.filter(id=int(cleaned)).exists():
                        branch_obj = (
                            Branch.objects.filter(name__icontains=cleaned).first()
                            or Branch.objects.filter(code__iexact=cleaned).first()
                        )
                        if branch_obj:
                            data["branch"] = branch_obj.id
                else:
                    branch_obj = (
                        Branch.objects.filter(name__iexact=cleaned).first()
                        or Branch.objects.filter(code__iexact=cleaned).first()
                        or Branch.objects.filter(name__icontains=cleaned).first()
                    )
                    if branch_obj:
                        data["branch"] = branch_obj.id

        return super().to_internal_value(data)

    class Meta:
        model = QuestionPaper
        fields = [
            "id",
            "title",
            "subject",
            "link",
            "file",
            "download_url",
            "syllabus",
            "pattern",
            "pattern_details",
            "branch",
            "branch_details",
            "year",
            "semester",
            "exam_year",
            "exam_type",
            "uploaded_by",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "download_url", "created_at", "updated_at"]


class SyllabusDataSerializer(serializers.ModelSerializer):
    pattern_details = PatternSerializer(
        source="pattern",
        read_only=True
    )
    branch_details = BranchSerializer(
        source="branch",
        read_only=True
    )
    pattern = serializers.PrimaryKeyRelatedField(
        queryset=Pattern.objects.all()
    )
    branch = serializers.PrimaryKeyRelatedField(
        queryset=Branch.objects.all(),
        required=False,
        allow_null=True
    )
    download_url = serializers.CharField(
        read_only=True
    )

    def to_internal_value(self, data):
        data = data.copy() if hasattr(data, "copy") else dict(data)

        # Allow passing pattern by name (e.g. '2019 Pattern' or '2019') or ID
        if "pattern" in data:
            pattern_val = data["pattern"]
            if isinstance(pattern_val, str):
                cleaned = pattern_val.strip()
                if cleaned.isdigit():
                    if not Pattern.objects.filter(id=int(cleaned)).exists():
                        pattern_obj = Pattern.objects.filter(name__icontains=cleaned).first()
                        if pattern_obj:
                            data["pattern"] = pattern_obj.id
                else:
                    pattern_obj = (
                        Pattern.objects.filter(name__iexact=cleaned).first()
                        or Pattern.objects.filter(name__icontains=cleaned).first()
                    )
                    if pattern_obj:
                        data["pattern"] = pattern_obj.id

        # Allow passing branch by name or code or ID
        if "branch" in data and data["branch"] is not None:
            branch_val = data["branch"]
            if isinstance(branch_val, str):
                cleaned = branch_val.strip()
                if cleaned.isdigit():
                    if not Branch.objects.filter(id=int(cleaned)).exists():
                        branch_obj = (
                            Branch.objects.filter(name__icontains=cleaned).first()
                            or Branch.objects.filter(code__iexact=cleaned).first()
                        )
                        if branch_obj:
                            data["branch"] = branch_obj.id
                else:
                    branch_obj = (
                        Branch.objects.filter(name__iexact=cleaned).first()
                        or Branch.objects.filter(code__iexact=cleaned).first()
                        or Branch.objects.filter(name__icontains=cleaned).first()
                    )
                    if branch_obj:
                        data["branch"] = branch_obj.id

        return super().to_internal_value(data)

    class Meta:
        model = SyllabusData
        fields = [
            "id",
            "name",
            "year",
            "branch",
            "branch_details",
            "pattern",
            "pattern_details",
            "description",
            "pdf_url",
            "file",
            "download_url",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "download_url", "created_at", "updated_at"]

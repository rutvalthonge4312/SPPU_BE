
import json
import re
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from quetion_paper.models import Pattern, Branch, QuestionPaper


# JSON file is in the same directory as this command.
JSON_FILE = Path(__file__).resolve().parent / "sppu_pyq_database.json"


# Branch mapping: JSON branch name -> database branch code(s).
BRANCH_CODES = {
    "Computer Engineering": ["COMP"],
    "Information Technology": ["IT"],
    "Artificial Intelligence & Data Science": ["AIDS"],
    "Artificial Intelligence & Machine Learning": ["AIML"],
    "Electronics & Telecommunication": ["ENTC"],
    "Electronics and Telecommunication": ["ENTC"],
    "Electronics & Computer Engineering": ["ECE"],
    "Electrical Engineering": ["ELECTRICAL"],
    "Mechanical Engineering": ["MECH"],
    "Civil Engineering": ["CIVIL"],
    "Robotics and Automation": ["ROBOTICS"],
    "Instrumentation & Control": ["INSTRUMENTATION"],
    "Chemical Engineering": ["CHEMICAL"],
    "Automobile Engineering": ["AUTOMOBILE"],
    "Mechatronics": ["MECHATRONICS"],
    "Printing": ["PRINTING"],
}


def extract_semesters(semester_text):
    """
    Odd semesters: 1, 3, 5, 7 -> 1
    Even semesters: 2, 4, 6, 8 -> 2

    Examples:
    Sem 1       -> [1]
    Sem 2       -> [2]
    Sem 1 & 2   -> [1, 2]
    Sem 3-8     -> [1, 2]
    Sem 5-8     -> [1, 2]
    """

    if not semester_text:
        return []

    numbers = set()

    matches = re.findall(
        r"(\d+)\s*-\s*(\d+)|(\d+)",
        str(semester_text)
    )

    for start, end, single in matches:

        if single:
            numbers.add(int(single))
        else:
            numbers.update(range(int(start), int(end) + 1))

    semesters = set()

    for number in numbers:
        if number % 2 != 0:
            semesters.add(1)
        else:
            semesters.add(2)

    return sorted(semesters)


def extract_exam_years(exam_year):
    """
    Extract calendar years.

    Examples:
    2022-2025       -> [2022, 2023, 2024, 2025]
    Apr 2025        -> [2025]
    Apr 2022-Apr 25 -> [2022, 2023, 2024, 2025]
    N/A             -> []
    """

    if not exam_year or str(exam_year).strip().upper() == "N/A":
        return []

    years = [
        int(year)
        for year in re.findall(r"\b20\d{2}\b", str(exam_year))
    ]

    if not years:
        return []

    if len(years) == 2 and years[1] > years[0]:
        return list(range(years[0], years[1] + 1))

    return sorted(set(years))


def get_branch_codes(branch_name):
    """
    Resolve JSON branch names to database branch codes.

    Common (All Branches):
        All branches in the database.

    AIDS / AI & ML:
        AIDS and AIML.

    ENTC / ECE:
        ENTC and ECE.

    All Other Branches:
        Instrumentation, Chemical, Automobile,
        Mechatronics and Printing.
    """

    branch_name = str(branch_name).strip()

    # Common papers: assign to every existing branch.
    if branch_name == "Common (All Branches)":
        return list(
            Branch.objects.values_list("code", flat=True)
        )

    # Combined AIDS and AI & ML papers.
    if "AIDS" in branch_name and "AI & ML" in branch_name:
        return ["AIDS", "AIML"]

    # Combined ENTC and ECE papers.
    if "ENTC" in branch_name and "ECE" in branch_name:
        return ["ENTC", "ECE"]

    # All other branches.
    if "All Other Branches" in branch_name:
        return [
            "INSTRUMENTATION",
            "CHEMICAL",
            "AUTOMOBILE",
            "MECHATRONICS",
            "PRINTING",
        ]

    # Mechatronics / Printing.
    if "Mechatronics" in branch_name and "Printing" in branch_name:
        return ["MECHATRONICS", "PRINTING"]

    # Individual branch matching.
    for name, codes in BRANCH_CODES.items():

        if name.lower() in branch_name.lower():
            return codes

    return []


class Command(BaseCommand):

    help = "Insert or update SPPU question papers from JSON"

    @transaction.atomic
    def handle(self, *args, **kwargs):

        # -----------------------------------------
        # 1. Check JSON file
        # -----------------------------------------

        self.stdout.write(
            f"Checking JSON file: {JSON_FILE}"
        )

        if not JSON_FILE.is_file():
            raise CommandError(
                f"JSON file not found: {JSON_FILE}"
            )

        # -----------------------------------------
        # 2. Load JSON data
        # -----------------------------------------

        try:
            with JSON_FILE.open("r", encoding="utf-8") as file:
                json_data = json.load(file)

        except json.JSONDecodeError as error:
            raise CommandError(
                f"Invalid JSON file: {error}"
            )

        question_papers_data = json_data.get(
            "question_papers", []
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully loaded {len(question_papers_data)} question papers."
            )
        )

        # -----------------------------------------
        # 3. Load patterns
        # -----------------------------------------

        patterns = {
            pattern.name: pattern
            for pattern in Pattern.objects.all()
        }

        created_count = 0
        updated_count = 0
        skipped_count = 0

        # -----------------------------------------
        # 4. Process question papers
        # -----------------------------------------

        for data in question_papers_data:

            subject_name = data.get("subject_name")
            pattern_name = data.get("pattern")
            branch_name = data.get("branch", "")

            # -------------------------------------
            # 5. Get pattern
            # -------------------------------------

            pattern = patterns.get(pattern_name)

            if not pattern:

                self.stdout.write(
                    self.style.WARNING(
                        f"Pattern not found: {pattern_name}"
                    )
                )

                skipped_count += 1
                continue

            # -------------------------------------
            # 6. Get branch codes
            # -------------------------------------

            branch_codes = get_branch_codes(branch_name)

            if not branch_codes:

                self.stdout.write(
                    self.style.WARNING(
                        f"Branch mapping missing: {branch_name}"
                    )
                )

                skipped_count += 1
                continue

            # Find matching branches in database.
            branches = list(
                Branch.objects.filter(
                    code__in=branch_codes
                )
            )

            found_codes = {
                branch.code for branch in branches
            }

            # Report missing branch codes.
            for code in branch_codes:

                if code not in found_codes:

                    self.stdout.write(
                        self.style.WARNING(
                            f"Branch not found in database: {code} "
                            f"(JSON branch: {branch_name})"
                        )
                    )

            if not branches:

                skipped_count += 1
                continue

            # -------------------------------------
            # 7. Extract semesters
            # -------------------------------------

            semesters = extract_semesters(
                data.get("semester")
            )

            if not semesters:

                self.stdout.write(
                    self.style.WARNING(
                        f"Semester not found: {subject_name}"
                    )
                )

                skipped_count += 1
                continue

            # -------------------------------------
            # 8. Extract exam years
            # -------------------------------------

            exam_years = extract_exam_years(
                data.get("exam_year")
            )

            if not exam_years:

                self.stdout.write(
                    self.style.WARNING(
                        f"Exam year unavailable, skipped: {subject_name}"
                    )
                )

                skipped_count += 1
                continue

            # -------------------------------------
            # 9. Prepare question paper data
            # -------------------------------------

            title = subject_name
            link = data.get("question_paper_link") or ""

            # -------------------------------------
            # 10. Insert or update records
            # -------------------------------------

            for branch in branches:

                for semester in semesters:

                    for exam_year in exam_years:

                        paper, created = (
                            QuestionPaper.objects.update_or_create(

                                title=title,

                                link=link,

                                pattern=pattern,

                                branch=branch,

                                year=exam_year,

                                semester=semester,

                                defaults={}
                            )
                        )

                        if created:
                            created_count += 1
                        else:
                            updated_count += 1

        # -----------------------------------------
        # 11. Display import summary
        # -----------------------------------------

        self.stdout.write("\n")

        self.stdout.write(
            self.style.SUCCESS(
                "========== QUESTION PAPER IMPORT COMPLETED =========="
            )
        )

        self.stdout.write(
            f"Total JSON records: {len(question_papers_data)}"
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Created: {created_count}"
            )
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Updated: {updated_count}"
            )
        )

        self.stdout.write(
            self.style.WARNING(
                f"Skipped: {skipped_count}"
            )
        )

        self.stdout.write(
            self.style.SUCCESS(
                "======================================================="
            )
        )

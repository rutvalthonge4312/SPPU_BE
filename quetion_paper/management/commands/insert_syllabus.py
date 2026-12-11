
from django.core.management.base import BaseCommand
from django.db import transaction

from quetion_paper.models import Pattern, Branch, SyllabusData


class Command(BaseCommand):
    help = "Insert data into the syllabus database"

    @transaction.atomic
    def handle(self, *args, **kwargs):

        # 1. Insert Patterns
        patterns_data = [
            {"name": "2019 Pattern"},
            {"name": "2024 Pattern"},
        ]

        patterns = {}

        for data in patterns_data:
            pattern, created = Pattern.objects.update_or_create(
                name=data["name"],
                defaults={
                    "is_active": True,
                    "created_by": "admin",
                    "updated_by": "admin",
                },
            )

            patterns[data["name"]] = pattern

            self.stdout.write(
                f"{'Created' if created else 'Updated'} Pattern: "
                f"{pattern.name} ({pattern.id})"
            )

        # 2. Insert Branches
        branches_data = [
            {"key": "Computer", "name": "Computer Engineering", "code": "COMP"},
            {"key": "IT", "name": "Information Technology", "code": "IT"},
            {"key": "AI & DS", "name": "Artificial Intelligence and Data Science", "code": "AIDS"},
            {"key": "AI & ML", "name": "Artificial Intelligence and Machine Learning", "code": "AIML"},
            {"key": "ENTC", "name": "Electronics and Telecommunication", "code": "ENTC"},
            {"key": "ECE", "name": "Electronics & Computer Engineering", "code": "ECE"},
            {"key": "Electrical", "name": "Electrical Engineering", "code": "ELE"},
            {"key": "Mechanical", "name": "Mechanical Engineering", "code": "MECH"},
            {"key": "Civil", "name": "Civil Engineering", "code": "CIVIL"},
            {"key": "Robotics", "name": "Robotics and Automation", "code": "ROBO"},
        ]

        branches = {}

        for data in branches_data:
            branch, created = Branch.objects.update_or_create(
                name=data["name"],
                defaults={
                    "code": data["code"],
                    "is_active": True,
                    "created_by": "admin",
                    "updated_by": "admin",
                },
            )

            branches[data["key"]] = branch

            self.stdout.write(
                f"{'Created' if created else 'Updated'} Branch: "
                f"{branch.name} ({branch.id})"
            )

        # 3. Insert Syllabus Data
        # Format:
        # (year, branch_key, pattern, name, description, pdf_url)
        # Use None for branch_key when syllabus applies to all branches.

        syllabus_data = [

            # ==========================================
            # 2019 PATTERN
            # ==========================================

            # FE
            (
                "FE", None, "2019 Pattern",
                "For All Branches",
                "First Year — 2024 Pattern",
                "https://coewpune.bharatividyapeeth.edu/media/pdf/FE_2024_Pattern_Syllabus_071024.pdf"
            ),

            # SE
            (
                "SE", "Computer", "2019 Pattern",
                "Computer Engineering",
                "Second Year Computer Engineering — 2019 Pattern",
                "https://aissmsioit.org/wp-content/uploads/2020/07/SESyllabusCompute.pdf"
            ),
            (
                "SE", "IT", "2019 Pattern",
                "Information Technology",
                "Second Year Information Technology — 2019 Pattern",
                "https://www.aitpune.com/Documents/IT/Syllabus-seit.pdf"
            ),
            (
                "SE", "AI & DS", "2019 Pattern",
                "AI & DS",
                "Second Year Artificial Intelligence & Data Science — 2019 Pattern",
                "https://aissmsioit.org/wp-content/uploads/2021/11/SE_AI-DS_Curriculam_2021_28.06.2021.pdf"
            ),
            (
                "SE", "AI & ML", "2019 Pattern",
                "AI & ML",
                "Second Year Artificial Intelligence & Machine Learning — 2019 Pattern",
                None
            ),
            (
                "SE", "Mechanical", "2019 Pattern",
                "Mechanical Engineering",
                "Second Year Mechanical Engineering — 2019 Pattern",
                "http://collegecirculars.unipune.ac.in/sites/documents/Syllabus2020/SE-Mechanical%20SW%20(Sandwich)%20%5B2019%20Course%5D_27.012021.pdf"
            ),
            (
                "SE", "Civil", "2019 Pattern",
                "Civil Engineering",
                "Second Year Civil Engineering — 2019 Pattern",
                "https://www.vpkbiet.org/syllabus/Civil/SE_CIVIL_SYLLABUS-_2019_course_Final.pdf"
            ),
            (
                "SE", "Electrical", "2019 Pattern",
                "Electrical Engineering",
                "Second Year Electrical Engineering — 2019 Pattern",
                "http://collegecirculars.unipune.ac.in/sites/documents/Syllabus2020/SE%20Electrical%20Engg.%202019%20Patt_30.062020.pdf"
            ),
            (
                "SE", "ENTC", "2019 Pattern",
                "ENTC Engineering",
                "Second Year Electronics & Telecommunication Engineering — 2019 Pattern",
                "https://aissmsioit.org/wp-content/uploads/2020/07/SE-E-Tc-and-Electronics-Engg.-2019-Patt_01.072020.pdf"
            ),
            (
                "SE", "ECE", "2019 Pattern",
                "Electronics & Communication Engineering (ECE)",
                "Second Year ECE — 2019 Pattern",
                None
            ),
            (
                "SE", "Robotics", "2019 Pattern",
                "Robotics and Automation",
                "Second Year Robotics & Automation — 2019 Pattern",
                None
            ),

            # TE
            (
                "TE", "Computer", "2019 Pattern",
                "Computer Engineering",
                "Third Year Computer Engineering — 2019 Pattern",
                "https://moderncoe.edu.in/mediaViewer?path=TE_Computer_2019_Course.pdf"
            ),
            (
                "TE", "IT", "2019 Pattern",
                "Information Technology",
                "Third Year Information Technology — 2019 Pattern",
                "https://moderncoe.edu.in/mediaViewer?path=T.E.-INFORMATION-TECHNOLOGY_2019_PATTERN.pdf"
            ),
            (
                "TE", "AI & DS", "2019 Pattern",
                "AI & DS",
                "Third Year Artificial Intelligence & Data Science — 2019 Pattern",
                "https://moderncoe.edu.in/mediaViewer?path=pdf/TE_AI-DS_Syllabus.pdf"
            ),
            (
                "TE", "AI & ML", "2019 Pattern",
                "AI & ML",
                "Third Year Artificial Intelligence & Machine Learning — 2019 Pattern",
                None
            ),
            (
                "TE", "Mechanical", "2019 Pattern",
                "Mechanical Engineering",
                "Third Year Mechanical Engineering — 2019 Pattern",
                None
            ),
            (
                "TE", "Civil", "2019 Pattern",
                "Civil Engineering",
                "Third Year Civil Engineering — 2019 Pattern",
                None
            ),
            (
                "TE", "Electrical", "2019 Pattern",
                "Electrical Engineering",
                "Third Year Electrical Engineering — 2019 Pattern",
                "https://moderncoe.edu.in/mediaViewer?path=TE-_Electrical_-Sullabus_2019-Course_28.07.2021.pdf"
            ),
            (
                "TE", "ENTC", "2019 Pattern",
                "ENTC Engineering",
                "Third Year Electronics & Telecommunication Engineering — 2019 Pattern",
                None
            ),
            (
                "TE", "ECE", "2019 Pattern",
                "ECE",
                "Third Year Electronics & Computer Engineering — 2019 Pattern",
                "https://moderncoe.edu.in/mediaViewer?path=TE-Electronics-and-Computer-syllabus.pdf"
            ),
            (
                "TE", "Robotics", "2019 Pattern",
                "Robotics and Automation",
                "Third Year Robotics & Automation — 2019 Pattern",
                None
            ),

            # BE
            (
                "BE", "Computer", "2019 Pattern",
                "Computer Engineering",
                "Final Year Computer Engineering — 2019 Pattern",
                "https://www.pccoer.com/computer/pdf/download21/BE-Computer-Engg-2019-Pattern.pdf"
            ),
            (
                "BE", "IT", "2019 Pattern",
                "Information Technology",
                "Final Year Information Technology — 2019 Pattern",
                None
            ),
            (
                "BE", "AI & DS", "2019 Pattern",
                "AI & DS",
                "Final Year Artificial Intelligence & Data Science — 2019 Pattern",
                "https://moderncoe.edu.in/mediaViewer?path=BE-AIDS-2020-Syllabus_03082023.pdf"
            ),
            (
                "BE", "AI & ML", "2019 Pattern",
                "AI & ML",
                "Final Year Artificial Intelligence & Machine Learning — 2019 Pattern",
                "https://moderncoe.edu.in/mediaViewer?path=BE_AIML_2020-Course.pdf"
            ),
            (
                "BE", "Mechanical", "2019 Pattern",
                "Mechanical Engineering",
                "Final Year Mechanical Engineering — 2019 Pattern",
                None
            ),
            (
                "BE", "Civil", "2019 Pattern",
                "Civil Engineering",
                "Final Year Civil Engineering — 2019 Pattern",
                None
            ),
            (
                "BE", "Electrical", "2019 Pattern",
                "Electrical Engineering",
                "Final Year Electrical Engineering — 2019 Pattern",
                "https://moderncoe.edu.in/mediaViewer?path=BE-Electrical-2019-Syllabus.pdf"
            ),
            (
                "BE", "ENTC", "2019 Pattern",
                "ENTC Engineering",
                "Final Year Electronics & Telecommunication Engineering — 2019 Pattern",
                None
            ),
            (
                "BE", "ECE", "2019 Pattern",
                "ECE",
                "Final Year Electronics & Computer Engineering — 2019 Pattern",
                "https://moderncoe.edu.in/mediaViewer?path=BE-Electronics-and-Computer-syllabus.pdf"
            ),
            (
                "BE", "Robotics", "2019 Pattern",
                "Robotics and Automation",
                "Final Year Robotics & Automation — 2019 Pattern",
                None
            ),

            # ==========================================
            # 2024 PATTERN
            # ==========================================

            # FE
            (
                "FE", None, "2024 Pattern",
                "All Engineering Branches",
                "First Year Engineering — 2024 Pattern",
                "https://coewpune.bharatividyapeeth.edu/media/pdf/FE_2024_Pattern_Syllabus_071024.pdf"
            ),

            # SE
            (
                "SE", "Computer", "2024 Pattern",
                "Computer Engineering",
                "Second Year Computer Engineering — 2024 Pattern",
                "https://sppuengineers.in/syllabus/"
            ),
            (
                "SE", "IT", "2024 Pattern",
                "Information Technology",
                "Second Year Information Technology — 2024 Pattern",
                "https://www.aitpune.com/Documents/IT/syllabus/SE%20Syllabus%202024%20Pattern1.pdf"
            ),
            (
                "SE", "AI & DS", "2024 Pattern",
                "AI & DS",
                "Second Year Artificial Intelligence & Data Science — 2024 Pattern",
                "https://sppuengineers.in/syllabus/"
            ),
            (
                "SE", "ENTC", "2024 Pattern",
                "ENTC Engineering",
                "Second Year Electronics & Telecommunication Engineering — 2024 Pattern",
                "https://sppuengineers.in/syllabus/"
            ),
            (
                "SE", "AI & ML", "2024 Pattern",
                "CSE (AI)",
                "Second Year Computer Science & Engineering (AI) — 2024 Pattern",
                "https://sppuengineers.in/syllabus/"
            ),
            (
                "SE", "Electrical", "2024 Pattern",
                "Electrical Engineering",
                "Second Year Electrical Engineering — 2024 Pattern",
                "https://sppuengineers.in/syllabus/"
            ),
            (
                "SE", "Mechanical", "2024 Pattern",
                "Mechanical Engineering",
                "Second Year Mechanical Engineering — 2024 Pattern",
                "https://sppuengineers.in/syllabus/"
            ),
            (
                "SE", "Civil", "2024 Pattern",
                "Civil Engineering",
                "Second Year Civil Engineering — 2024 Pattern",
                "https://sppuengineers.in/syllabus/"
            ),

            # TE
            (
                "TE", "Computer", "2024 Pattern",
                "Computer Engineering",
                "Third Year Computer Engineering — 2024 Pattern",
                "https://sppuengineers.in/syllabus/"
            ),
            (
                "TE", "IT", "2024 Pattern",
                "Information Technology",
                "Third Year Information Technology — 2024 Pattern",
                "https://sppuengineers.in/syllabus/"
            ),
            (
                "TE", "AI & DS", "2024 Pattern",
                "AI & DS",
                "Third Year Artificial Intelligence & Data Science — 2024 Pattern",
                "https://sppuengineers.in/syllabus/"
            ),
            (
                "TE", "ENTC", "2024 Pattern",
                "ENTC Engineering",
                "Third Year Electronics & Telecommunication Engineering — 2024 Pattern",
                "https://sppuengineers.in/syllabus/"
            ),
            (
                "TE", "AI & ML", "2024 Pattern",
                "AI & ML",
                "Third Year Artificial Intelligence & Machine Learning — 2024 Pattern",
                "https://sppuengineers.in/syllabus/"
            ),
            (
                "TE", "ECE", "2024 Pattern",
                "ECE",
                "Third Year Electronics & Computer Engineering — 2024 Pattern",
                "https://sppuengineers.in/syllabus/"
            ),
            (
                "TE", "Electrical", "2024 Pattern",
                "Electrical Engineering",
                "Third Year Electrical Engineering — 2024 Pattern",
                "https://sppuengineers.in/syllabus/"
            ),
            (
                "TE", "Mechanical", "2024 Pattern",
                "Mechanical Engineering",
                "Third Year Mechanical Engineering — 2024 Pattern",
                "https://sppuengineers.in/syllabus/"
            ),

            # BE
            (
                "BE", "Computer", "2024 Pattern",
                "Computer Engineering",
                "Final Year Computer Engineering — 2024 Pattern",
                None
            ),
            (
                "BE", "IT", "2024 Pattern",
                "Information Technology",
                "Final Year Information Technology — 2024 Pattern",
                None
            ),
            (
                "BE", "AI & DS", "2024 Pattern",
                "AI & DS",
                "Final Year Artificial Intelligence & Data Science — 2024 Pattern",
                None
            ),
            (
                "BE", "ENTC", "2024 Pattern",
                "ENTC Engineering",
                "Final Year Electronics & Telecommunication Engineering — 2024 Pattern",
                None
            ),
            (
                "BE", "AI & ML", "2024 Pattern",
                "AI & ML",
                "Final Year Artificial Intelligence & Machine Learning — 2024 Pattern",
                None
            ),
            (
                "BE", "ECE", "2024 Pattern",
                "ECE",
                "Final Year Electronics & Computer Engineering — 2024 Pattern",
                None
            ),
            (
                "BE", "Electrical", "2024 Pattern",
                "Electrical Engineering",
                "Final Year Electrical Engineering — 2024 Pattern",
                None
            ),
            (
                "BE", "Mechanical", "2024 Pattern",
                "Mechanical Engineering",
                "Final Year Mechanical Engineering — 2024 Pattern",
                None
            ),
            (
                "BE", "Civil", "2024 Pattern",
                "Civil Engineering",
                "Final Year Civil Engineering — 2024 Pattern",
                None
            ),
        ]

        # 4. Insert Syllabus Records
        for data in syllabus_data:

            year, branch_key, pattern_name, name, description, pdf_url = data

            lookup = {
                "year": year,
                "branch": branches[branch_key] if branch_key else None,
                "pattern": patterns[pattern_name],
            }
            defaults = {
                "name": name,
                "description": description,
                "pdf_url": pdf_url,
                "is_active": True,
                "created_by": "admin",
                "updated_by": "admin",
            }

            syllabus, created = SyllabusData.objects.update_or_create(
                **lookup,
                defaults=defaults,
            )

            self.stdout.write(
                f"{'Created' if created else 'Updated'} Syllabus: "
                f"{syllabus.name} - {syllabus.year} - "
                f"{syllabus.pattern.name} ({syllabus.id})"
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Syllabus data inserted successfully! "
                f"Total records processed: {len(syllabus_data)}"
            )
        )

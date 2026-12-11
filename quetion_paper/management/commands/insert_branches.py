
from django.core.management.base import BaseCommand
from django.db import transaction

from quetion_paper.models import Branch


class Command(BaseCommand):
    help = "Create missing branches and update icons for all engineering branches"

    def handle(self, *args, **kwargs):

        branches = [
            {
                "name": "Computer Engineering",
                "code": "COMP",
                "icon": "💻",
            },
            {
                "name": "Information Technology",
                "code": "IT",
                "icon": "🖥️",
            },
            {
                "name": "Artificial Intelligence & Data Science",
                "code": "AIDS",
                "icon": "🤖",
            },
            {
                "name": "Artificial Intelligence & Machine Learning",
                "code": "AIML",
                "icon": "🧠",
            },
            {
                "name": "Electronics & Telecommunication",
                "code": "ENTC",
                "icon": "📡",
            },
            {
                "name": "Electronics & Computer Engineering",
                "code": "ECE",
                "icon": "⚡",
            },
            {
                "name": "Electrical Engineering",
                "code": "ELEC",
                "icon": "🔌",
            },
            {
                "name": "Mechanical Engineering",
                "code": "MECH",
                "icon": "⚙️",
            },
            {
                "name": "Civil Engineering",
                "code": "CIVIL",
                "icon": "🏗️",
            },
            {
                "name": "Robotics & Automation",
                "code": "ROBO",
                "icon": "🦾",
            },
        ]

        created_count = 0
        updated_count = 0

        with transaction.atomic():

            for item in branches:

                branch, created = Branch.objects.update_or_create(
                    name=item["name"],
                    defaults={
                        "code": item["code"],
                        "icon": item["icon"],
                        "is_active": True,
                    }
                )

                if created:
                    created_count += 1

                    self.stdout.write(
                        self.style.SUCCESS(
                            f"Created Branch: {branch.name} {branch.icon}"
                        )
                    )

                else:
                    updated_count += 1

                    self.stdout.write(
                        self.style.WARNING(
                            f"Updated Branch: {branch.name} {branch.icon}"
                        )
                    )

        self.stdout.write("\n" + "=" * 45)

        self.stdout.write(
            self.style.SUCCESS(
                f"Created Branches: {created_count}"
            )
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Updated Branches: {updated_count}"
            )
        )

        self.stdout.write(
            self.style.SUCCESS(
                "All engineering branches processed successfully!"
            )
        )

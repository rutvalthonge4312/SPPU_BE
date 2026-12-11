from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from .models import Branch, Pattern, QuestionPaper, SyllabusData


class QuestionPaperAPITestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

        self.pattern_2019 = Pattern.objects.create(name="2019 Pattern", is_active=True)
        self.pattern_2024 = Pattern.objects.create(name="2024 Pattern", is_active=True)

        self.branch_it = Branch.objects.create(name="Information Technology", code="IT")
        self.branch_comp = Branch.objects.create(name="Computer Engineering", code="COMP")

        self.paper1 = QuestionPaper.objects.create(
            title="Data Structures and Algorithms",
            subject="Data Structures and Algorithms",
            link="https://example.com/dsa.pdf",
            pattern=self.pattern_2019,
            branch=self.branch_it,
            year="SE",
            semester="Semester 3",
            exam_year="May 2023",
        )
        self.paper2 = QuestionPaper.objects.create(
            title="Java Programming",
            subject="Java Programming",
            link="https://example.com/java.pdf",
            pattern=self.pattern_2024,
            branch=self.branch_comp,
            year="TE",
            semester="Semester 5",
            exam_year="Dec 2024",
        )

        self.syl1 = SyllabusData.objects.create(
            name="Computer Engineering",
            year="SE",
            branch=self.branch_comp,
            pattern=self.pattern_2019,
            pdf_url="https://example.com/se_comp.pdf",
            description="Second Year Computer Engineering - 2019 Pattern",
        )
        self.syl2 = SyllabusData.objects.create(
            name="Computer Engineering",
            year="TE",
            branch=self.branch_comp,
            pattern=self.pattern_2019,
            pdf_url="https://example.com/te_comp.pdf",
            description="Third Year Computer Engineering - 2019 Pattern",
        )

    def test_get_all_question_papers(self):
        response = self.client.get("/api/question-papers/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_filter_by_year(self):
        response = self.client.get("/api/question-papers/?year=SE")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["year"], "SE")

    def test_filter_by_branch_name(self):
        response = self.client.get("/api/question-papers/?branch=Computer")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["title"], "Java Programming")

    def test_filter_by_pattern_name(self):
        response = self.client.get("/api/question-papers/?pattern=2019")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["title"], "Data Structures and Algorithms")

    def test_filter_by_subject(self):
        response = self.client.get("/api/question-papers/?subject=Algorithms")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_post_question_paper_with_ids(self):
        payload = {
            "title": "Database Systems",
            "subject": "Database Management Systems",
            "link": "https://example.com/dbms.pdf",
            "pattern": self.pattern_2019.id,
            "branch": self.branch_it.id,
            "year": "SE",
            "semester": "Semester 4",
        }
        response = self.client.post("/api/question-papers/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["title"], "Database Systems")
        self.assertEqual(response.data["pattern_details"]["name"], "2019 Pattern")

    def test_post_question_paper_with_names_and_syllabus_alias(self):
        payload = {
            "title": "Machine Learning",
            "syllabus": "https://example.com/ml.pdf",
            "pattern": "2024 Pattern",
            "branch": "Computer Engineering",
            "year": "BE",
        }
        response = self.client.post("/api/post-question-paper/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["link"], "https://example.com/ml.pdf")
        self.assertEqual(response.data["branch_details"]["name"], "Computer Engineering")

    def test_get_detail_put_delete(self):
        # GET
        response = self.client.get(f"/api/question-papers/{self.paper1.id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], self.paper1.title)

        # PATCH
        response = self.client.patch(
            f"/api/question-papers/{self.paper1.id}/",
            {"year": "BE"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["year"], "BE")

        # DELETE
        response = self.client.delete(f"/api/question-papers/{self.paper1.id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(QuestionPaper.objects.filter(id=self.paper1.id).exists())

    def test_get_syllabus_and_filtering(self):
        # Filter by year
        res = self.client.get("/api/syllabus/?year=SE")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res.data), 1)
        self.assertEqual(res.data[0]["year"], "SE")

        # Filter by pattern
        res = self.client.get("/api/syllabus/?pattern=2019")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res.data), 2)

    def test_post_and_update_syllabus(self):
        payload = {
            "name": "Information Technology",
            "year": "SE",
            "branch": self.branch_it.id,
            "pattern": self.pattern_2019.id,
            "pdf_url": "https://example.com/se_it.pdf",
        }
        res = self.client.post("/api/syllabus/", payload, format="json")
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        syl_id = res.data["id"]

        # Detail GET
        detail_res = self.client.get(f"/api/syllabus/{syl_id}/")
        self.assertEqual(detail_res.status_code, status.HTTP_200_OK)
        self.assertEqual(detail_res.data["name"], "Information Technology")

        # DELETE
        del_res = self.client.delete(f"/api/syllabus/{syl_id}/")
        self.assertEqual(del_res.status_code, status.HTTP_204_NO_CONTENT)

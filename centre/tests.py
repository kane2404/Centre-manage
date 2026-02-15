from datetime import date

from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from .models import AttendanceRecord, Student, User


class CoreWorkflowTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(username='admin', password='pass1234', role=User.Roles.ADMIN)
        self.parent = User.objects.create_user(username='parent1', password='pass1234', role=User.Roles.PARENT)
        self.student = Student.objects.create(
            first_name='Alice',
            last_name='Doe',
            date_of_birth=date(2015, 4, 1),
            level='CM1',
            rfid_uid='RFID-001',
            parent=self.parent,
        )
        self.client = APIClient()

    def test_admin_rfid_checkin(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.post(reverse('rfid-checkin'), {'rfid_uid': 'RFID-001'}, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(AttendanceRecord.objects.count(), 1)

    def test_parent_can_read_child_attendance(self):
        AttendanceRecord.objects.create(student=self.student)
        self.client.force_authenticate(user=self.parent)
        response = self.client.get(reverse('parent-attendance'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)

from datetime import date
from decimal import Decimal

from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import render
from rest_framework import generics, status, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import AttendanceRecord, Book, BorrowRecord, CityReport, Grade, SponsorMessage, Student, Subsidy, User
from .permissions import IsAdminOrStaff
from .serializers import (
    AttendanceSerializer,
    BookSerializer,
    BorrowSerializer,
    CityReportSerializer,
    GradeSerializer,
    RFIDScanSerializer,
    SponsorMessageSerializer,
    StudentSerializer,
    SubsidySerializer,
)


@login_required
def dashboard(request):
    role = request.user.role
    context = {'role': role}

    if role in {User.Roles.ADMIN, User.Roles.STAFF}:
        context.update(
            {
                'students_count': Student.objects.filter(is_active=True).count(),
                'today_attendance': AttendanceRecord.objects.filter(check_in__date=date.today()).count(),
                'active_loans': BorrowRecord.objects.filter(returned_at__isnull=True).count(),
                'subsidy_total': Subsidy.objects.aggregate(total=Sum('amount'))['total'] or Decimal('0'),
            }
        )

    if role == User.Roles.PARENT:
        children = Student.objects.filter(parent=request.user)
        context['children'] = children
        context['attendance'] = AttendanceRecord.objects.filter(student__in=children)[:20]

    if role == User.Roles.SPONSOR:
        sponsored_students = Student.objects.filter(sponsor=request.user)
        context['sponsored_students'] = sponsored_students
        context['grades'] = Grade.objects.filter(student__in=sponsored_students)[:20]
        context['messages'] = SponsorMessage.objects.filter(sponsor=request.user)[:20]

    return render(request, 'centre/dashboard.html', context)


class StudentViewSet(viewsets.ModelViewSet):
    queryset = Student.objects.all()
    serializer_class = StudentSerializer
    permission_classes = [IsAdminOrStaff]


class AttendanceViewSet(viewsets.ModelViewSet):
    queryset = AttendanceRecord.objects.select_related('student').all()
    serializer_class = AttendanceSerializer
    permission_classes = [IsAdminOrStaff]


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminOrStaff])
def rfid_checkin(request):
    serializer = RFIDScanSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    student = generics.get_object_or_404(Student, rfid_uid=serializer.validated_data['rfid_uid'], is_active=True)

    attendance = AttendanceRecord.objects.create(student=student, source=AttendanceRecord.Source.RFID, recorded_by=request.user)
    return Response(AttendanceSerializer(attendance).data, status=status.HTTP_201_CREATED)


class ParentAttendanceView(generics.ListAPIView):
    serializer_class = AttendanceSerializer

    def get_queryset(self):
        return AttendanceRecord.objects.filter(student__parent=self.request.user)


class ParentBorrowHistoryView(generics.ListAPIView):
    serializer_class = BorrowSerializer

    def get_queryset(self):
        return BorrowRecord.objects.filter(student__parent=self.request.user)


class SponsorGradeView(generics.ListAPIView):
    serializer_class = GradeSerializer

    def get_queryset(self):
        return Grade.objects.filter(student__sponsor=self.request.user)


class SponsorMessageViewSet(viewsets.ModelViewSet):
    serializer_class = SponsorMessageSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role in {User.Roles.ADMIN, User.Roles.STAFF}:
            return SponsorMessage.objects.all()
        return SponsorMessage.objects.filter(sponsor=user)

    def perform_create(self, serializer):
        serializer.save(sponsor=self.request.user)


class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    permission_classes = [IsAdminOrStaff]


class BorrowViewSet(viewsets.ModelViewSet):
    queryset = BorrowRecord.objects.all()
    serializer_class = BorrowSerializer
    permission_classes = [IsAdminOrStaff]


class GradeViewSet(viewsets.ModelViewSet):
    queryset = Grade.objects.all()
    serializer_class = GradeSerializer
    permission_classes = [IsAdminOrStaff]


class SubsidyViewSet(viewsets.ModelViewSet):
    queryset = Subsidy.objects.all()
    serializer_class = SubsidySerializer
    permission_classes = [IsAdminOrStaff]


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminOrStaff])
def generate_city_report(request):
    subsidy_total = Subsidy.objects.aggregate(total=Sum('amount'))['total'] or Decimal('0')
    report = CityReport.objects.create(
        report_month=date.today().replace(day=1),
        generated_by=request.user,
        attendance_total=AttendanceRecord.objects.count(),
        active_students=Student.objects.filter(is_active=True).count(),
        books_borrowed=BorrowRecord.objects.count(),
        subsidy_total=subsidy_total,
        notes=request.data.get('notes', ''),
    )
    return Response(CityReportSerializer(report).data, status=status.HTTP_201_CREATED)


class CityReportViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = CityReport.objects.all()
    serializer_class = CityReportSerializer
    permission_classes = [IsAdminOrStaff]

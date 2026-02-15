from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AttendanceViewSet,
    BookViewSet,
    BorrowViewSet,
    CityReportViewSet,
    GradeViewSet,
    ParentAttendanceView,
    ParentBorrowHistoryView,
    SponsorGradeView,
    SponsorMessageViewSet,
    StudentViewSet,
    SubsidyViewSet,
    dashboard,
    generate_city_report,
    rfid_checkin,
)

router = DefaultRouter()
router.register('students', StudentViewSet, basename='student')
router.register('attendance', AttendanceViewSet, basename='attendance')
router.register('books', BookViewSet, basename='book')
router.register('borrows', BorrowViewSet, basename='borrow')
router.register('grades', GradeViewSet, basename='grade')
router.register('messages', SponsorMessageViewSet, basename='message')
router.register('subsidies', SubsidyViewSet, basename='subsidy')
router.register('city-reports', CityReportViewSet, basename='city-report')

urlpatterns = [
    path('', dashboard, name='dashboard'),
    path('api/', include(router.urls)),
    path('api/iot/rfid-checkin/', rfid_checkin, name='rfid-checkin'),
    path('api/parent/attendance/', ParentAttendanceView.as_view(), name='parent-attendance'),
    path('api/parent/borrow-history/', ParentBorrowHistoryView.as_view(), name='parent-borrow-history'),
    path('api/sponsor/grades/', SponsorGradeView.as_view(), name='sponsor-grades'),
    path('api/reports/generate/', generate_city_report, name='generate-city-report'),
]

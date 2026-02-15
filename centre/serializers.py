from rest_framework import serializers

from .models import AttendanceRecord, Book, BorrowRecord, CityReport, Grade, SponsorMessage, Student, Subsidy


class StudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Student
        fields = ['id', 'first_name', 'last_name', 'level', 'rfid_uid', 'parent', 'sponsor']


class AttendanceSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.__str__', read_only=True)

    class Meta:
        model = AttendanceRecord
        fields = ['id', 'student', 'student_name', 'check_in', 'source', 'recorded_by']


class RFIDScanSerializer(serializers.Serializer):
    rfid_uid = serializers.CharField(max_length=128)


class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = '__all__'


class BorrowSerializer(serializers.ModelSerializer):
    class Meta:
        model = BorrowRecord
        fields = '__all__'


class GradeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Grade
        fields = '__all__'


class SponsorMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = SponsorMessage
        fields = '__all__'


class SubsidySerializer(serializers.ModelSerializer):
    class Meta:
        model = Subsidy
        fields = '__all__'


class CityReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = CityReport
        fields = '__all__'

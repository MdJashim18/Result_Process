from django.core.management.base import BaseCommand
from first_app.models import GradeScale  # আপনার app name অনুযায়ী change করুন

class Command(BaseCommand):
    help = 'Seed grade scale data'
    
    def handle(self, *args, **options):
        grade_scales = [
            {'min': 80, 'max': 100, 'letter': 'A+', 'point': 4.00},
            {'min': 75, 'max': 79, 'letter': 'A', 'point': 3.75},
            {'min': 70, 'max': 74, 'letter': 'A-', 'point': 3.50},
            {'min': 65, 'max': 69, 'letter': 'B+', 'point': 3.25},
            {'min': 60, 'max': 64, 'letter': 'B', 'point': 3.00},
            {'min': 55, 'max': 59, 'letter': 'B-', 'point': 2.75},
            {'min': 50, 'max': 54, 'letter': 'C+', 'point': 2.50},
            {'min': 45, 'max': 49, 'letter': 'C', 'point': 2.25},
            {'min': 40, 'max': 44, 'letter': 'D', 'point': 2.00},
            {'min': 0, 'max': 39, 'letter': 'F', 'point': 0.00},
        ]
        
        for scale in grade_scales:
            GradeScale.objects.get_or_create(
                minimum_mark=scale['min'],
                maximum_mark=scale['max'],
                defaults={
                    'letter_grade': scale['letter'],
                    'grade_point': scale['point']
                }
            )
        
        self.stdout.write(self.style.SUCCESS('Grade scales seeded successfully!'))
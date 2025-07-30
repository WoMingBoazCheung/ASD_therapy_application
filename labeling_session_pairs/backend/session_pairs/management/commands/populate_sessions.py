import os
from django.core.management.base import BaseCommand
from session_pairs.models import Session

class Command(BaseCommand):
    help = 'Scans the sample_data directory and populates the Session model with session folder names.'

    def handle(self, *args, **options):
        sample_data_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../../../sample_data'))
        self.stdout.write(f'Scanning directory: {sample_data_dir}')

        try:
            sessions_in_dir = {d for d in os.listdir(sample_data_dir) if os.path.isdir(os.path.join(sample_data_dir, d))}
            self.stdout.write(f'Found {len(sessions_in_dir)} directories.')

            # Get sessions already in the database
            sessions_in_db = set(Session.objects.values_list('name', flat=True))

            # Add new sessions
            new_sessions = sessions_in_dir - sessions_in_db
            for session_name in new_sessions:
                Session.objects.create(name=session_name)
            self.stdout.write(self.style.SUCCESS(f'Added {len(new_sessions)} new sessions.'))

            # Remove old sessions
            old_sessions = sessions_in_db - sessions_in_dir
            Session.objects.filter(name__in=old_sessions).delete()
            self.stdout.write(self.style.SUCCESS(f'Removed {len(old_sessions)} old sessions.'))

        except FileNotFoundError:
            self.stderr.write(self.style.ERROR(f'Directory not found: {sample_data_dir}'))
        except Exception as e:
            self.stderr.write(self.style.ERROR(f'An error occurred: {e}'))

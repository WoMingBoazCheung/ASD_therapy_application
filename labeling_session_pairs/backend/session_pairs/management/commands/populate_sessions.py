import os
import json
from django.core.management.base import BaseCommand
from session_pairs.models import Session

class Command(BaseCommand):
    help = 'Scans the sample_data directory, populates the Session model, and loads associated JSON data.'

    def handle(self, *args, **options):
        sample_data_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../../../sample_data'))
        self.stdout.write(f'Scanning directory: {sample_data_dir}')

        try:
            sessions_in_dir = {d for d in os.listdir(sample_data_dir) if os.path.isdir(os.path.join(sample_data_dir, d))}
            self.stdout.write(f'Found {len(sessions_in_dir)} directories.')

            # Update or create sessions in the database
            for session_name in sessions_in_dir:
                session_dir_path = os.path.join(sample_data_dir, session_name)
                json_data_list = []
                
                # Find and load all .json files in the directory
                for filename in os.listdir(session_dir_path):
                    if filename.endswith('.json'):
                        file_path = os.path.join(session_dir_path, filename)
                        try:
                            with open(file_path, 'r') as f:
                                json_data_list.append(json.load(f))
                        except json.JSONDecodeError:
                            self.stderr.write(self.style.ERROR(f'Error decoding JSON from {file_path}'))
                        except Exception as e:
                            self.stderr.write(self.style.ERROR(f'Error reading {file_path}: {e}'))
                
                # Update or create the session object
                session, created = Session.objects.update_or_create(
                    name=session_name,
                    defaults={'data': json_data_list}
                )
                if created:
                    self.stdout.write(f'Created new session: {session_name}')
                else:
                    self.stdout.write(f'Updated existing session: {session_name}')

            # Remove sessions from DB that are no longer in the directory
            sessions_in_db = set(Session.objects.values_list('name', flat=True))
            old_sessions = sessions_in_db - sessions_in_dir
            if old_sessions:
                Session.objects.filter(name__in=old_sessions).delete()
                self.stdout.write(self.style.SUCCESS(f'Removed {len(old_sessions)} old sessions.'))

            self.stdout.write(self.style.SUCCESS('Session database is now up to date.'))

        except FileNotFoundError:
            self.stderr.write(self.style.ERROR(f'Directory not found: {sample_data_dir}'))
        except Exception as e:
            self.stderr.write(self.style.ERROR(f'An unexpected error occurred: {e}'))
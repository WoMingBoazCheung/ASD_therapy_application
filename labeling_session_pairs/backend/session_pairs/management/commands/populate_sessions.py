import os
import json
from django.core.management.base import BaseCommand
from session_pairs.models import Session

class Command(BaseCommand):
    help = 'Scans the sample_data directory and populates the Session model with optimized keypoint data for all people.'

    def handle(self, *args, **options):
        sample_data_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../../../sample_data'))
        self.stdout.write(f'Scanning directory: {sample_data_dir}')

        try:
            sessions_in_dir = {d for d in os.listdir(sample_data_dir) if os.path.isdir(os.path.join(sample_data_dir, d))}
            self.stdout.write(f'Found {len(sessions_in_dir)} directories.')

            for session_name in sessions_in_dir:
                session_dir_path = os.path.join(sample_data_dir, session_name)
                session_frames_data = []
                
                json_files = sorted([f for f in os.listdir(session_dir_path) if f.endswith('.json')])

                for filename in json_files:
                    file_path = os.path.join(session_dir_path, filename)
                    try:
                        with open(file_path, 'r') as f:
                            data = json.load(f)
                            people_in_frame = []
                            if data.get('people'):
                                for person in data['people']:
                                    keypoints = person.get('pose_keypoints_2d', [])
                                    if keypoints:
                                        people_in_frame.append(keypoints)
                            session_frames_data.append(people_in_frame)
                    except (json.JSONDecodeError, IOError) as e:
                        self.stderr.write(self.style.ERROR(f'Error processing {file_path}: {e}'))
                        session_frames_data.append([]) # Append empty for corrupt files
                
                session, created = Session.objects.update_or_create(
                    name=session_name,
                    defaults={'data': session_frames_data}
                )
                status = "Created" if created else "Updated"
                self.stdout.write(f'{status} session: {session_name} with {len(session_frames_data)} frames.')

            sessions_in_db = set(Session.objects.values_list('name', flat=True))
            old_sessions = sessions_in_db - sessions_in_dir
            if old_sessions:
                count, _ = Session.objects.filter(name__in=old_sessions).delete()
                self.stdout.write(self.style.SUCCESS(f'Removed {count} old sessions.'))

            self.stdout.write(self.style.SUCCESS('Session database is now up to date.'))

        except FileNotFoundError:
            self.stderr.write(self.style.ERROR(f'Directory not found: {sample_data_dir}'))
        except Exception as e:
            self.stderr.write(self.style.ERROR(f'An unexpected error occurred: {e}'))

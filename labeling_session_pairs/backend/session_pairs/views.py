from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_GET
import json
import random
from .models import SessionComparison, Session

@csrf_exempt
@require_POST
def add_comparison(request):
    try:
        data = json.loads(request.body)
        session_id_1 = data.get('session_id_1')
        session_id_2 = data.get('session_id_2')
        preferred = data.get('preferred')

        if preferred not in [1, 2]:
            return JsonResponse({'error': "The 'preferred' value must be either 1 or 2."}, status=400)

        comparison = SessionComparison.objects.create(
            session_id_1=session_id_1,
            session_id_2=session_id_2,
            preferred=preferred
        )

        return JsonResponse({'message': f'Successfully added comparison: {session_id_1} vs {session_id_2} -> Preferred: {preferred}'}, status=201)

    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@require_GET
def get_session_pair(request):
    try:
        session_names = list(Session.objects.values_list('name', flat=True))
        
        if len(session_names) < 2:
            return JsonResponse({
                'error': 'Not enough sessions in the database to form a pair. Run the populate_sessions command.'
            }, status=500)

        session_1, session_2 = random.sample(session_names, 2)
        
        return JsonResponse({'session_1': session_1, 'session_2': session_2}, status=200)

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

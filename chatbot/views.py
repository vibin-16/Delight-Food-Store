from django.shortcuts import render

# Create your views here.
from django.http import JsonResponse
import openai
from django.conf import settings
from openai import OpenAI


def get_response(request):
    user_message = request.GET.get('msg', '').strip()
    if not user_message:
        return JsonResponse({'reply': 'Type a message and try again.'}, status=400)
    if not settings.OPENAI_API_KEY:
        return JsonResponse({'reply': 'The chat assistant is not configured yet.'})

    try:
        response = OpenAI(api_key=settings.OPENAI_API_KEY).chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a helpful assistant for an e-commerce website."},
                {"role": "user", "content": user_message},
            ]
        )
        reply = (response.choices[0].message.content or '').strip()
    except Exception:
        reply = "Sorry, I couldn't respond at the moment."

    return JsonResponse({'reply': reply})

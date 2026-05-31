import json
import os
import random
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Q
from django.conf import settings
from .models import Category, Word, Progress


def home(request):
    categories = Category.objects.all()
    words_count = Word.objects.count()
    return render(request, 'words/home.html', {
        'categories': categories,
        'words_count': words_count,
    })


def category_list(request):
    categories = Category.objects.all()
    return render(request, 'words/category_list.html', {'categories': categories})


def word_list(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    words = Word.objects.filter(category=category)
    return render(request, 'words/word_list.html', {
        'category': category,
        'words': words,
    })


def word_detail(request, word_id):
    word = get_object_or_404(Word, id=word_id)
    words_in_category = list(
        Word.objects.filter(category=word.category).order_by('id')
    )
    current_index = next(
        (i for i, w in enumerate(words_in_category) if w.id == word.id), None
    )
    prev_word = words_in_category[current_index - 1] if current_index > 0 else None
    next_word = words_in_category[current_index + 1] if current_index < len(words_in_category) - 1 else None

    is_learned = False
    if request.user.is_authenticated:
        is_learned = Progress.objects.filter(
            user=request.user,
            word=word,
            completed=True
        ).exists()

    # Landmarks
    landmarks_data = None
    landmarks_path = os.path.join(settings.MEDIA_ROOT, 'landmarks.json')
    if os.path.exists(landmarks_path):
        with open(landmarks_path, 'r', encoding='utf-8') as f:
            all_landmarks = json.load(f)
            landmarks_data = all_landmarks.get(str(word.id))

    return render(request, 'words/word_detail.html', {
        'word': word,
        'is_learned': is_learned,
        'prev_word': prev_word,
        'next_word': next_word,
        'current_index': current_index + 1,
        'total_in_category': len(words_in_category),
        'landmarks_data': json.dumps(landmarks_data) if landmarks_data else 'null',
    })


@login_required
@require_POST
def mark_learned(request, word_id):
    word = get_object_or_404(Word, id=word_id)
    progress, created = Progress.objects.get_or_create(
        user=request.user,
        word=word
    )
    if not progress.completed:
        progress.completed = True
        progress.viewed = True
        progress.save()
    return JsonResponse({'learned': True})


@login_required
def profile(request):
    learned = Progress.objects.filter(
        user=request.user,
        completed=True
    ).select_related('word__category').order_by('-updated_at')

    total_words = Word.objects.count()
    learned_count = learned.count()
    percent = round((learned_count / total_words * 100) if total_words > 0 else 0)

    categories = Category.objects.all()
    cat_progress = []
    for cat in categories:
        total = Word.objects.filter(category=cat).count()
        done = Progress.objects.filter(
            user=request.user,
            word__category=cat,
            completed=True
        ).count()
        cat_progress.append({
            'category': cat,
            'total': total,
            'done': done,
            'percent': round((done / total * 100) if total > 0 else 0),
        })

    return render(request, 'users/profile.html', {
        'learned_words': learned,
        'total_words': total_words,
        'learned_count': learned_count,
        'percent': percent,
        'cat_progress': cat_progress,
    })


def search(request):
    query = request.GET.get('q', '').strip()
    category_id = request.GET.get('category', '').strip()
    categories = Category.objects.all()
    results = []

    if query or category_id:
        results = Word.objects.select_related('category')
        if query:
            results = results.filter(Q(word_text__icontains=query))
        if category_id:
            results = results.filter(category_id=category_id)

    selected_category = None
    if category_id:
        try:
            selected_category = Category.objects.get(id=category_id)
        except Category.DoesNotExist:
            pass

    return render(request, 'words/search.html', {
        'query': query,
        'results': results,
        'count': len(results) if results else 0,
        'categories': categories,
        'selected_category': selected_category,
        'selected_category_id': category_id,
    })


@login_required
def quiz(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    words = list(Word.objects.filter(category=category))

    if len(words) < 4:
        return render(request, 'words/quiz.html', {
            'error': "Quiz uchun kamida 4 ta so'z kerak!",
            'category': category,
        })

    random.shuffle(words)
    questions = []
    for word in words:
        wrong = random.sample([w for w in words if w.id != word.id], 3)
        options = wrong + [word]
        random.shuffle(options)
        questions.append({
            'word': word,
            'options': options,
            'answer_id': word.id,
        })

    questions_json = json.dumps([
        {
            'word_text': q['word'].word_text,
            'video_url': q['word'].sign_video.url if q['word'].sign_video else '',
            'answer_id': q['answer_id'],
            'options': [{'id': o.id, 'text': o.word_text} for o in q['options']],
        }
        for q in questions
    ])

    return render(request, 'words/quiz.html', {
        'category': category,
        'questions_json': questions_json,
    })


@login_required
@require_POST
def quiz_result(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    data = json.loads(request.body)
    answers = data.get('answers', {})

    correct = 0
    total = len(answers)
    for word_id, selected_id in answers.items():
        if str(word_id) == str(selected_id):
            correct += 1
            try:
                word = Word.objects.get(id=word_id)
                progress, _ = Progress.objects.get_or_create(
                    user=request.user,
                    word=word
                )
                if not progress.completed:
                    progress.completed = True
                    progress.viewed = True
                    progress.save()
            except Word.DoesNotExist:
                pass

    return JsonResponse({'correct': correct, 'total': total})
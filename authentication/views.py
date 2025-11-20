from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.csrf import csrf_protect
from django.http import JsonResponse, HttpResponse
from django.core.files.storage import default_storage
from django.conf import settings
import os
import json
import pyttsx3
import speech_recognition as sr
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
import pickle
from .forms import RegisterForm, LoginForm
from .models import CustomUser, ReadingMaterial, ReadingAttempt, PerformanceMetrics

@csrf_protect
def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('dashboard')
    else:
        form = RegisterForm()
    return render(request, 'register.html', {'form': form})

@csrf_protect
def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, 'Login successful!')
                return redirect('dashboard')
            else:
                messages.error(request, 'Invalid credentials')
    else:
        form = LoginForm()
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')

@login_required
def dashboard_view(request):
    user = request.user
    if user.role == 'admin':
        total_users = CustomUser.objects.count()
        total_materials = ReadingMaterial.objects.count()
        total_attempts = ReadingAttempt.objects.count()
        recent_attempts = ReadingAttempt.objects.order_by('-start_time')[:5]
        return render(request, 'admin_dashboard.html', {
            'user': user,
            'total_users': total_users,
            'total_materials': total_materials,
            'total_attempts': total_attempts,
            'recent_attempts': recent_attempts
        })
    else:
        return render(request, 'user_dashboard.html', {'user': user})

@login_required
def upload_reading_material(request):
    if request.user.role not in ['teacher', 'admin']:
        messages.error(request, 'Only teachers and admins can upload materials.')
        return redirect('dashboard')
    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        language = request.POST.get('language', 'en')
        course = request.POST.get('course', '')
        grade_level = request.POST.get('grade_level', '')
        ReadingMaterial.objects.create(
            title=title,
            content=content,
            language=language,
            course=course,
            grade_level=grade_level,
            uploaded_by=request.user
        )
        messages.success(request, 'Reading material uploaded successfully.')
        return redirect('dashboard')
    return render(request, 'upload_material.html')

@login_required
def list_reading_materials(request):
    materials = ReadingMaterial.objects.all()
    return render(request, 'reading_materials.html', {'materials': materials})

@login_required
def list_courses(request):
    courses = ReadingMaterial.objects.values_list('course', flat=True).distinct().exclude(course='')
    grades = ['Beginner', 'Intermediate', 'Advanced']
    return render(request, 'courses.html', {'courses': courses, 'grades': grades})

@login_required
def list_materials_by_grade(request, grade_level):
    materials = ReadingMaterial.objects.filter(grade_level=grade_level)
    return render(request, 'reading_materials.html', {'materials': materials, 'grade_level': grade_level})

@login_required
def tts_playback(request, material_id):
    material = get_object_or_404(ReadingMaterial, id=material_id)
    engine = pyttsx3.init()
    engine.setProperty('rate', 150)  # Adjust speed
    engine.setProperty('voice', 'english' if material.language == 'en' else 'filipino')  # Adjust voice
    audio_file = f"tts_{material_id}.mp3"
    engine.save_to_file(material.content, audio_file)
    engine.runAndWait()
    # Return audio file response
    with open(audio_file, 'rb') as f:
        response = HttpResponse(f.read(), content_type='audio/mpeg')
        response['Content-Disposition'] = f'attachment; filename="{audio_file}"'
    os.remove(audio_file)
    return response

@login_required
def record_reading_attempt(request, material_id):
    if request.user.role != 'student':
        messages.error(request, 'Only students can record attempts.')
        return redirect('dashboard')
    material = get_object_or_404(ReadingMaterial, id=material_id)
    if request.method == 'POST' and request.FILES.get('audio'):
        attempt = ReadingAttempt.objects.create(
            student=request.user,
            material=material,
            audio_recording=request.FILES['audio']
        )
        # Analyze attempt
        analyze_attempt(attempt)
        messages.success(request, 'Attempt recorded and analyzed.')
        return redirect('dashboard')
    return render(request, 'record_attempt.html', {'material': material})

def analyze_attempt(attempt):
    # Speech recognition
    recognizer = sr.Recognizer()
    with sr.AudioFile(attempt.audio_recording.path) as source:
        audio = recognizer.record(source)
    try:
        transcribed_text = recognizer.recognize_google(audio)
    except sr.UnknownValueError:
        transcribed_text = ""
    except sr.RequestError:
        transcribed_text = ""

    # Calculate accuracy (simple word match)
    original_words = set(attempt.material.content.lower().split())
    transcribed_words = set(transcribed_text.lower().split())
    accuracy = len(original_words.intersection(transcribed_words)) / len(original_words) if original_words else 0

    # Reading rate (words per minute, assume 1 min for simplicity)
    reading_rate = len(transcribed_words)

    # Detect skipped words
    skipped_words = len(original_words - transcribed_words)

    # Detect mispronunciations (simple: words in transcribed but not in original, or vice versa)
    mispronunciations = len(transcribed_words - original_words)

    # Load ML model
    with open('reading_level_model.pkl', 'rb') as f:
        model, vectorizer = pickle.load(f)

    # Predict level using model
    features = f"{accuracy} {reading_rate} {mispronunciations}"
    X = vectorizer.transform([features])
    predicted_level = model.predict(X)[0]

    PerformanceMetrics.objects.create(
        attempt=attempt,
        transcribed_text=transcribed_text,
        accuracy_score=accuracy,
        reading_rate=reading_rate,
        reading_level=predicted_level,
        mispronunciations=mispronunciations,
        skipped_words=skipped_words
    )

@login_required
def generate_report(request):
    if request.user.role not in ['teacher', 'admin']:
        messages.error(request, 'Only teachers and admins can generate reports.')
        return redirect('dashboard')
    attempts = ReadingAttempt.objects.all()
    metrics = PerformanceMetrics.objects.all()
    return render(request, 'report.html', {'attempts': attempts, 'metrics': metrics})

@login_required
def manage_users(request):
    if request.user.role != 'admin':
        messages.error(request, 'Only admins can manage users.')
        return redirect('dashboard')
    users = CustomUser.objects.all()
    return render(request, 'manage_users.html', {'users': users})

@login_required
def system_settings(request):
    if request.user.role != 'admin':
        messages.error(request, 'Only admins can access system settings.')
        return redirect('dashboard')
    return render(request, 'system_settings.html')

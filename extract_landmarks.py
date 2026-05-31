import cv2
import mediapipe as mp
import numpy as np
import json
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from words.models import Word

mp_hands = mp.solutions.hands

def normalize_landmarks(landmarks_flat):
    pts = np.array(landmarks_flat).reshape(21, 3)
    wrist = pts[0]
    pts = pts - wrist
    scale = np.max(np.linalg.norm(pts, axis=1))
    if scale > 0:
        pts = pts / scale
    return pts.flatten().tolist()

def extract_best_frames(video_path, n_frames=10):
    cap = cv2.VideoCapture(video_path)
    good_frames = []

    with mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        min_detection_confidence=0.4,
        min_tracking_confidence=0.4,
    ) as hands:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb)
            if results.multi_hand_landmarks:
                hand = results.multi_hand_landmarks[0]
                flat = []
                for lm in hand.landmark:
                    flat.extend([lm.x, lm.y, lm.z])
                if len(flat) == 63:
                    normalized = normalize_landmarks(flat)
                    good_frames.append(normalized)

    cap.release()

    if not good_frames:
        return None

    total = len(good_frames)
    if total <= n_frames:
        selected = good_frames
    else:
        start = total // 4
        end = 3 * total // 4
        middle = good_frames[start:end]
        step = max(1, len(middle) // n_frames)
        selected = middle[::step][:n_frames]

    return selected

def process_all_words():
    words = Word.objects.filter(sign_video__isnull=False).exclude(sign_video='')
    output = {}

    print(f"Jami {words.count()} ta so'z topildi\n")

    for word in words:
        video_path = word.sign_video.path
        print(f"Qayta ishlanmoqda: {word.word_text}...")

        frames = extract_best_frames(video_path)
        if frames:
            output[word.id] = {
                'word': word.word_text,
                'frames': frames,
            }
            print(f"  ✓ {word.word_text} — {len(frames)} ta frame saqlandi")
        else:
            print(f"  ✗ {word.word_text} — qo'l topilmadi")

    os.makedirs('media', exist_ok=True)
    with open('media/landmarks.json', 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"\nTayyor! {len(output)} ta so'z saqlandi → media/landmarks.json")

if __name__ == '__main__':
    process_all_words()
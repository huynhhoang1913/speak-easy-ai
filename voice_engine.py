"""
SPEAK EASY AI - Voice & AI Matching Engine
Xử lý logic so khớp ngôn ngữ cá nhân hóa (My Voice Profile) với RapidFuzz,
và tổng hợp giọng nói Text-To-Speech (TTS).
"""

import os
import io
import re
import time
import asyncio
import hashlib
from concurrent.futures import ThreadPoolExecutor
from typing import List, Dict, Any, Tuple
from rapidfuzz import fuzz
from gtts import gTTS
import edge_tts
import database

# Cache thư mục audio tạm thời
AUDIO_CACHE_DIR = os.path.join(os.path.dirname(__file__), "audio_cache")
os.makedirs(AUDIO_CACHE_DIR, exist_ok=True)
_TTS_EXECUTOR = ThreadPoolExecutor(max_workers=2)


def normalize_vietnamese_text(text: str) -> str:
    """Chuẩn hóa ký tự, khoảng trắng và chữ thường."""
    if not text:
        return ""
    text = text.lower().strip()
    text = re.sub(r'[,\.?!:;\"\']', '', text)
    text = re.sub(r'\s+', ' ', text)
    return text


def apply_token_mappings(raw_text: str, profile_id: int) -> Tuple[str, List[str]]:
    """
    Áp dụng bảng ánh xạ từ vựng biến âm (Token level mapping).
    Ví dụ: 'xinh xào' -> 'xin chào', 'uốn lác' -> 'uống nước'.
    """
    norm_text = normalize_vietnamese_text(raw_text)
    mappings = database.get_mispronounced_mappings(profile_id)
    replaced_tokens = []

    # Sắp xếp từ dài trước để tránh thế trùng lặp
    sorted_mappings = sorted(mappings, key=lambda m: len(m["spoken_word"]), reverse=True)

    for item in sorted_mappings:
        spoken = normalize_vietnamese_text(item["spoken_word"])
        corrected = item["corrected_word"]
        if not spoken:
            continue
        pattern = rf"(?<!\w){re.escape(spoken)}(?!\w)"
        if re.search(pattern, norm_text):
            norm_text = re.sub(pattern, corrected, norm_text)
            replaced_tokens.append(f"'{spoken}' ➔ '{corrected}'")

    return norm_text, replaced_tokens


def match_personalized_phrase(raw_input: str, profile_id: int, threshold: float = 40.0) -> Dict[str, Any]:
    """
    Thuật toán nhận diện & so khớp thông minh My Voice Profile:
    1. Chuẩn hóa chuỗi đầu vào.
    2. Thay thế các biến âm đã học trong từ điển cá nhân.
    3. So khớp với toàn bộ mẫu câu trong hồ sơ bằng RapidFuzz (Phonetic & Target).
    4. Xếp hạng và trả về phương án tốt nhất kèm các gợi ý phụ.
    """
    if not raw_input or not raw_input.strip():
        return {
            "best_match": None,
            "fallback_text": "",
            "confidence": 0.0,
            "candidates": [],
            "replaced_tokens": [],
            "preprocessed_text": "",
            "elapsed_ms": 0.0
        }

    t0 = time.perf_counter()

    # Bước 1 & 2: Token level mapping
    preprocessed_text, replaced_tokens = apply_token_mappings(raw_input, profile_id)
    norm_input = normalize_vietnamese_text(raw_input)
    norm_prep = normalize_vietnamese_text(preprocessed_text)

    # Lấy danh sách câu mẫu từ profile
    all_phrases = database.get_all_phrases(profile_id)
    scored_candidates = []

    for phrase in all_phrases:
        target = phrase["target_phrase"]
        phonetic = phrase["user_phonetic_input"] or ""

        norm_target = normalize_vietnamese_text(target)
        norm_phonetic = normalize_vietnamese_text(phonetic)

        # Tính toán các chỉ số tương đồng RapidFuzz
        # 1. So khớp với Target Phrase sau khi đã thế biến âm
        score_prep_target = fuzz.token_sort_ratio(norm_prep, norm_target)
        # 2. So khớp với User Phonetic Input (mẫu phát âm đặc trưng)
        score_raw_phonetic = fuzz.token_sort_ratio(norm_input, norm_phonetic) if norm_phonetic else 0
        # 3. So khớp cục bộ Partial Ratio (hữu ích khi người dùng nói câu dài chứa cụm mẫu)
        score_partial = fuzz.partial_ratio(norm_prep, norm_target)

        # Trọng số tối ưu hóa: lấy điểm cao nhất giữa các phép so khớp
        base_score = max(score_prep_target, score_raw_phonetic, (score_partial * 0.9))

        # Điểm thưởng thói quen (Favorite & Usage frequency)
        frequency_bonus = min(phrase["usage_count"] * 0.3, 5.0)
        favorite_bonus = 3.0 if phrase["is_favorite"] else 0.0
        final_score = min(base_score + frequency_bonus + favorite_bonus, 100.0)

        if final_score >= threshold:
            scored_candidates.append({
                "phrase_id": phrase["id"],
                "target_phrase": target,
                "category": phrase["category"],
                "confidence": round(final_score, 1),
                "is_favorite": phrase["is_favorite"],
                "usage_count": phrase["usage_count"]
            })

    # Sắp xếp theo độ tin cậy giảm dần
    scored_candidates.sort(key=lambda x: x["confidence"], reverse=True)

    best_match = scored_candidates[0] if scored_candidates else None
    top_candidates = scored_candidates[1:4] if len(scored_candidates) > 1 else []

    # Nếu không có câu nào vượt ngưỡng threshold, giữ lại câu đã qua xử lý biến âm
    fallback_text = preprocessed_text.strip().capitalize() if preprocessed_text else raw_input.strip()
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)

    return {
        "best_match": best_match,
        "fallback_text": fallback_text,
        "confidence": best_match["confidence"] if best_match else 50.0,
        "candidates": top_candidates,
        "replaced_tokens": replaced_tokens,
        "preprocessed_text": preprocessed_text,
        "elapsed_ms": elapsed_ms
    }


async def _edge_tts_bytes(text: str, voice: str, rate_str: str) -> bytes:
    """Sinh âm thanh MP3 bất đồng bộ bằng Microsoft Edge-TTS."""
    communicate = edge_tts.Communicate(text, voice=voice, rate=rate_str)
    buf = io.BytesIO()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            buf.write(chunk["data"])
    return buf.getvalue()


def _run_async_coro(coro_fn, *args):
    """Chạy coroutine an toàn dù thread hiện tại đã có event loop hay chưa."""
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(coro_fn(*args))
    return _TTS_EXECUTOR.submit(lambda: asyncio.run(coro_fn(*args))).result(timeout=15)


def synthesize_speech(
    text: str,
    speed: float = 1.0,
    voice: str = "vi-VN-HoaiMyNeural",
) -> bytes:
    """
    Tạo âm thanh giọng nói tiếng Việt tự nhiên qua Edge-TTS (hỗ trợ chọn giọng Nam/Nữ
    và tốc độ mượt), tự động dự phòng bằng gTTS nếu mất kết nối Edge-TTS.
    Có cache file cục bộ giúp các câu nói nhanh 1 chạm phát tức thì.
    """
    if not text or not text.strip():
        text = "Xin chào"
    clean_text = text.strip()
    selected_voice = voice or "vi-VN-HoaiMyNeural"
    pct = max(-50, min(50, round((float(speed) - 1.0) * 100)))
    rate_str = f"{pct:+d}%"

    cache_key = hashlib.md5(f"{selected_voice}|{rate_str}|{clean_text}".encode("utf-8")).hexdigest()
    cache_path = os.path.join(AUDIO_CACHE_DIR, f"{cache_key}.mp3")
    if os.path.exists(cache_path) and os.path.getsize(cache_path) > 0:
        with open(cache_path, "rb") as f:
            return f.read()

    audio_bytes = b""
    try:
        audio_bytes = _run_async_coro(_edge_tts_bytes, clean_text, selected_voice, rate_str)
    except Exception:
        audio_bytes = b""

    if not audio_bytes:
        is_slow = True if speed < 0.9 else False
        tts = gTTS(text=clean_text, lang="vi", slow=is_slow)
        fp = io.BytesIO()
        tts.write_to_fp(fp)
        audio_bytes = fp.getvalue()

    if audio_bytes:
        try:
            with open(cache_path, "wb") as f:
                f.write(audio_bytes)
        except OSError:
            pass

    return audio_bytes

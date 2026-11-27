"""
SPEAK EASY AI - Database Management Module (SQLite)
Quản lý cơ sở dữ liệu cho Hồ sơ giọng nói cá nhân (My Voice Profile),
từ điển ánh xạ biến âm, danh mục mẫu câu và nhật ký phản hồi người dùng.
"""

import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Any, Optional

DB_PATH = os.path.join(os.path.dirname(__file__), "speakeasy.db")

CANONICAL_CATEGORIES = [
    "Chào hỏi",
    "Ăn uống",
    "Y tế & Khẩn cấp",
    "Di chuyển",
    "Sinh hoạt",
    "Thường dùng",
]

VOICE_OPTIONS = {
    "vi-VN-HoaiMyNeural": "Nữ – Hoài My (Truyền cảm)",
    "vi-VN-NamMinhNeural": "Nam – Minh (Rõ ràng)",
}


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Khởi tạo cấu trúc các bảng và nạp dữ liệu mẫu ban đầu."""
    with get_connection() as conn:
        cursor = conn.cursor()

        # 1. Bảng Hồ sơ người dùng (Profiles)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                condition_desc TEXT,
                voice_gender TEXT DEFAULT 'vi-VN-HoaiMyNeural',
                speech_speed REAL DEFAULT 1.0,
                is_active INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 2. Bảng Danh mục mẫu câu cá nhân (Profile Phrases)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS profile_phrases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id INTEGER,
                category TEXT NOT NULL,
                target_phrase TEXT NOT NULL,
                user_phonetic_input TEXT,
                usage_count INTEGER DEFAULT 0,
                is_favorite INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (profile_id) REFERENCES profiles(id)
            )
        """)

        # 3. Bảng Ánh xạ từ ngữ biến âm (Token Mispronounced Mappings)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS mispronounced_mappings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id INTEGER,
                spoken_word TEXT NOT NULL,
                corrected_word TEXT NOT NULL,
                frequency INTEGER DEFAULT 1,
                last_used TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(profile_id, spoken_word),
                FOREIGN KEY (profile_id) REFERENCES profiles(id)
            )
        """)

        # 4. Bảng Nhật ký tương tác & Học thích ứng (Feedback Logs)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS feedback_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id INTEGER,
                raw_input TEXT NOT NULL,
                matched_output TEXT,
                final_output TEXT NOT NULL,
                was_edited INTEGER DEFAULT 0,
                confidence_score REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (profile_id) REFERENCES profiles(id)
            )
        """)

        conn.commit()

        # Kiểm tra xem đã có dữ liệu mẫu chưa, nếu chưa thì tạo profile mặc định
        cursor.execute("SELECT COUNT(*) as count FROM profiles")
        count = cursor.fetchone()["count"]
        if count == 0:
            _seed_initial_data(cursor, conn)


def _seed_initial_data(cursor, conn):
    """Nạp dữ liệu mẫu thực tế về phát âm tiếng Việt."""
    # Tạo profile mặc định
    cursor.execute("""
        INSERT INTO profiles (name, condition_desc, voice_gender, speech_speed, is_active)
        VALUES (?, ?, ?, ?, ?)
    """, ("Nguyễn Văn A (Hồ sơ mẫu)", "Khó phát âm phụ âm đầu & biến âm thanh điệu", "vi-VN-HoaiMyNeural", 1.0, 1))
    profile_id = cursor.lastrowid

    # Danh sách mẫu câu theo ngữ cảnh
    sample_phrases = [
        # Chào hỏi & Xã giao
        (profile_id, "Chào hỏi", "Xin chào mọi người", "xinh xào mội người", 12, 1),
        (profile_id, "Chào hỏi", "Cảm ơn bạn rất nhiều", "cảm ưn pạn rắt chìu", 9, 1),
        (profile_id, "Chào hỏi", "Hẹn gặp lại nhé", "hịn gập nại nhé", 5, 0),
        (profile_id, "Chào hỏi", "Chúc một ngày tốt lành", "túc mụt ngài tốt nành", 4, 0),
        (profile_id, "Chào hỏi", "Tôi tên là An, rất vui được gặp bạn", "tôi teng nà ang, rắt vui đực gập pạn", 7, 1),

        # Ăn uống & Mua sắm
        (profile_id, "Ăn uống", "Cho tôi xin một cốc nước ấm", "to tôi in mụt cốc nác ấm", 15, 1),
        (profile_id, "Ăn uống", "Tôi muốn ăn cơm gà", "tôi mún ngăng tơm gà", 8, 1),
        (profile_id, "Ăn uống", "Tính tiền giúp tôi nhé", "tín tìn dúp tôi nhé", 11, 1),
        (profile_id, "Ăn uống", "Cho tôi xem thực đơn với", "to tôi tem thực đưng với", 6, 0),
        (profile_id, "Ăn uống", "Món này bao nhiêu tiền một phần", "móng nài pao chiêu tìn mụt phằng", 5, 0),

        # Y tế & Khẩn cấp
        (profile_id, "Y tế & Khẩn cấp", "Làm ơn gọi giúp tôi bác sĩ", "nàm ơn gọi dúp tôi pác xĩ", 3, 1),
        (profile_id, "Y tế & Khẩn cấp", "Tôi bị đau đầu và tức ngực", "tôi pị đau đầu và tức ngực", 4, 1),
        (profile_id, "Y tế & Khẩn cấp", "Tôi cần uống thuốc đúng giờ", "tôi cằng uốn tuốc đún giờ", 6, 1),
        (profile_id, "Y tế & Khẩn cấp", "Tôi cảm thấy chóng mặt khó thở", "tôi cảm tái tóng mặt kó thở", 2, 1),

        # Di chuyển & Đời sống
        (profile_id, "Di chuyển", "Cho tôi đi về bến xe miền đông", "to tôi đi về pến te mìng đông", 7, 1),
        (profile_id, "Di chuyển", "Dừng xe ở ngã tư giúp tôi", "dừn te ở ngã tư dúp tôi", 8, 0),
        (profile_id, "Di chuyển", "Làm ơn chỉ giúp tôi đường ra bến xe buýt", "nàm ơn tỉ dúp tôi đừn ra pến te buýt", 3, 0),
    ]

    cursor.executemany("""
        INSERT INTO profile_phrases (profile_id, category, target_phrase, user_phonetic_input, usage_count, is_favorite)
        VALUES (?, ?, ?, ?, ?, ?)
    """, sample_phrases)

    # Từ điển ánh xạ từ vựng biến âm (Token level mapping)
    sample_mappings = [
        (profile_id, "xinh xào", "xin chào", 12),
        (profile_id, "in trào", "xin chào", 8),
        (profile_id, "cảm ưn", "cảm ơn", 10),
        (profile_id, "rắt chìu", "rất nhiều", 8),
        (profile_id, "mụt cốc nác", "một cốc nước", 14),
        (profile_id, "uốn lác", "uống nước", 15),
        (profile_id, "uốn tuốc", "uống thuốc", 7),
        (profile_id, "ngăng tơm", "ăn cơm", 9),
        (profile_id, "tín tìn", "tính tiền", 11),
        (profile_id, "pác xĩ", "bác sĩ", 6),
        (profile_id, "dúp tôi", "giúp tôi", 16),
        (profile_id, "to tôi", "cho tôi", 18),
        (profile_id, "tóng mặt", "chóng mặt", 4),
        (profile_id, "pến te", "bến xe", 9),
        (profile_id, "nàm ơn", "làm ơn", 13),
    ]

    cursor.executemany("""
        INSERT INTO mispronounced_mappings (profile_id, spoken_word, corrected_word, frequency)
        VALUES (?, ?, ?, ?)
    """, sample_mappings)

    # Một vài feedback log mẫu để vẽ biểu đồ thống kê
    sample_logs = [
        (profile_id, "xinh xào mội người", "Xin chào mọi người", "Xin chào mọi người", 0, 94.5),
        (profile_id, "to tôi in mụt cốc nác ấm", "Cho tôi xin một cốc nước ấm", "Cho tôi xin một cốc nước ấm", 0, 96.2),
        (profile_id, "tôi mún ngăng tơm", "Tôi muốn ăn cơm", "Tôi muốn ăn cơm gà", 1, 88.0),
        (profile_id, "tín tìn dúp", "Tính tiền giúp tôi nhé", "Tính tiền giúp tôi nhé", 0, 92.1),
        (profile_id, "nàm ơn gọi pác xĩ", "Làm ơn gọi giúp tôi bác sĩ", "Làm ơn gọi giúp tôi bác sĩ", 0, 95.0),
    ]

    cursor.executemany("""
        INSERT INTO feedback_logs (profile_id, raw_input, matched_output, final_output, was_edited, confidence_score)
        VALUES (?, ?, ?, ?, ?, ?)
    """, sample_logs)

    conn.commit()


# --- Các hàm thao tác CRUD ---

def get_active_profile() -> Optional[Dict[str, Any]]:
    """Lấy thông tin profile đang được kích hoạt."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM profiles WHERE is_active = 1 ORDER BY id ASC LIMIT 1")
        row = cursor.fetchone()
        if not row:
            cursor.execute("SELECT * FROM profiles ORDER BY id ASC LIMIT 1")
            row = cursor.fetchone()
        return dict(row) if row else None


def get_all_profiles() -> List[Dict[str, Any]]:
    """Lấy danh sách tất cả hồ sơ người dùng."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM profiles ORDER BY is_active DESC, id ASC")
        return [dict(row) for row in cursor.fetchall()]


def set_active_profile(profile_id: int):
    """Chuyển hồ sơ đang hoạt động."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE profiles SET is_active = 0")
        cursor.execute("UPDATE profiles SET is_active = 1 WHERE id = ?", (profile_id,))
        conn.commit()


def create_profile(
    name: str,
    condition_desc: str,
    voice_gender: str = "vi-VN-HoaiMyNeural",
    speech_speed: float = 1.0,
) -> int:
    """Tạo hồ sơ người dùng mới và kích hoạt ngay."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE profiles SET is_active = 0")
        cursor.execute(
            """
            INSERT INTO profiles (name, condition_desc, voice_gender, speech_speed, is_active)
            VALUES (?, ?, ?, ?, 1)
            """,
            (name.strip(), condition_desc.strip(), voice_gender, speech_speed),
        )
        profile_id = cursor.lastrowid
        # Nạp vài câu thiết yếu cho hồ sơ mới để có thể dùng ngay
        starter_phrases = [
            (profile_id, "Chào hỏi", "Xin chào mọi người", "", 0, 1),
            (profile_id, "Ăn uống", "Cho tôi xin một cốc nước ấm", "", 0, 1),
            (profile_id, "Y tế & Khẩn cấp", "Làm ơn gọi giúp tôi bác sĩ", "", 0, 1),
        ]
        cursor.executemany(
            """
            INSERT INTO profile_phrases (profile_id, category, target_phrase, user_phonetic_input, usage_count, is_favorite)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            starter_phrases,
        )
        conn.commit()
        return profile_id


def update_profile_settings(
    profile_id: int,
    voice_gender: str,
    speech_speed: float,
    condition_desc: str,
    name: Optional[str] = None,
):
    """Cập nhật tùy chọn giọng đọc, tốc độ, tên và mô tả tình trạng."""
    with get_connection() as conn:
        cursor = conn.cursor()
        if name is not None and name.strip():
            cursor.execute(
                """
                UPDATE profiles
                SET name = ?, voice_gender = ?, speech_speed = ?, condition_desc = ?
                WHERE id = ?
                """,
                (name.strip(), voice_gender, speech_speed, condition_desc.strip(), profile_id),
            )
        else:
            cursor.execute(
                """
                UPDATE profiles
                SET voice_gender = ?, speech_speed = ?, condition_desc = ?
                WHERE id = ?
                """,
                (voice_gender, speech_speed, condition_desc.strip(), profile_id),
            )
        conn.commit()


def get_all_phrases(profile_id: int, category: Optional[str] = None) -> List[Dict[str, Any]]:
    """Lấy danh sách các câu trong hồ sơ cá nhân."""
    with get_connection() as conn:
        cursor = conn.cursor()
        if category and category != "Tất cả":
            cursor.execute("""
                SELECT * FROM profile_phrases
                WHERE profile_id = ? AND category = ?
                ORDER BY is_favorite DESC, usage_count DESC, id DESC
            """, (profile_id, category))
        else:
            cursor.execute("""
                SELECT * FROM profile_phrases
                WHERE profile_id = ?
                ORDER BY is_favorite DESC, usage_count DESC, id DESC
            """, (profile_id,))
        return [dict(row) for row in cursor.fetchall()]


def get_favorite_phrases(profile_id: int, limit: int = 6) -> List[Dict[str, Any]]:
    """Lấy các mẫu câu yêu thích / khẩn cấp để hiển thị trên bảng Nói nhanh 1 chạm."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT * FROM profile_phrases
            WHERE profile_id = ? AND is_favorite = 1
            ORDER BY usage_count DESC, id ASC
            LIMIT ?
            """,
            (profile_id, limit),
        )
        rows = [dict(row) for row in cursor.fetchall()]
        if not rows:
            cursor.execute(
                """
                SELECT * FROM profile_phrases
                WHERE profile_id = ?
                ORDER BY usage_count DESC, id ASC
                LIMIT ?
                """,
                (profile_id, limit),
            )
            rows = [dict(row) for row in cursor.fetchall()]
        return rows


def add_phrase(
    profile_id: int,
    category: str,
    target_phrase: str,
    user_phonetic_input: str,
    is_favorite: int = 0,
) -> int:
    """Thêm một mẫu câu mới vào hồ sơ."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO profile_phrases (profile_id, category, target_phrase, user_phonetic_input, is_favorite)
            VALUES (?, ?, ?, ?, ?)
        """, (profile_id, category, target_phrase, user_phonetic_input, is_favorite))
        conn.commit()
        return cursor.lastrowid


def save_or_favorite_phrase(
    profile_id: int,
    category: str,
    target_phrase: str,
    user_phonetic_input: str = "",
) -> str:
    """
    Lưu mẫu câu vào danh sách yêu thích (tránh tạo trùng lặp nếu câu đã tồn tại).
    Trả về 'created' hoặc 'updated'.
    """
    clean_target = target_phrase.strip()
    clean_phonetic = user_phonetic_input.strip()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, user_phonetic_input FROM profile_phrases
            WHERE profile_id = ? AND LOWER(TRIM(target_phrase)) = LOWER(?)
            LIMIT 1
            """,
            (profile_id, clean_target),
        )
        existing = cursor.fetchone()
        if existing:
            new_phonetic = existing["user_phonetic_input"] or clean_phonetic
            cursor.execute(
                """
                UPDATE profile_phrases
                SET is_favorite = 1, user_phonetic_input = ?
                WHERE id = ?
                """,
                (new_phonetic, existing["id"]),
            )
            conn.commit()
            return "updated"

        cursor.execute(
            """
            INSERT INTO profile_phrases (profile_id, category, target_phrase, user_phonetic_input, is_favorite)
            VALUES (?, ?, ?, ?, 1)
            """,
            (profile_id, category, clean_target, clean_phonetic),
        )
        conn.commit()
        return "created"


def delete_phrase(phrase_id: int):
    """Xóa mẫu câu."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM profile_phrases WHERE id = ?", (phrase_id,))
        conn.commit()


def toggle_favorite_phrase(phrase_id: int):
    """Bật/tắt trạng thái yêu thích."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE profile_phrases SET is_favorite = 1 - is_favorite WHERE id = ?", (phrase_id,))
        conn.commit()


def increment_phrase_usage(phrase_id: int):
    """Tăng số lần sử dụng của câu."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE profile_phrases SET usage_count = usage_count + 1 WHERE id = ?", (phrase_id,))
        conn.commit()


def get_mispronounced_mappings(profile_id: int) -> List[Dict[str, Any]]:
    """Lấy danh sách các từ ngữ ánh xạ biến âm."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM mispronounced_mappings
            WHERE profile_id = ?
            ORDER BY frequency DESC, id DESC
        """, (profile_id,))
        return [dict(row) for row in cursor.fetchall()]


def delete_mapping(mapping_id: int):
    """Xóa một ánh xạ biến âm khỏi từ điển cá nhân."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM mispronounced_mappings WHERE id = ?", (mapping_id,))
        conn.commit()


def record_feedback(profile_id: int, raw_input: str, matched_output: str, final_output: str, confidence: float):
    """
    Ghi nhận phản hồi của người dùng và tự động học thích ứng:
    Nếu người dùng sửa đổi, lưu ánh xạ vào bảng mispronounced_mappings.
    """
    was_edited = 1 if raw_input.strip() != final_output.strip() and matched_output.strip() != final_output.strip() else 0
    with get_connection() as conn:
        cursor = conn.cursor()
        # Lưu log
        cursor.execute("""
            INSERT INTO feedback_logs (profile_id, raw_input, matched_output, final_output, was_edited, confidence_score)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (profile_id, raw_input, matched_output, final_output, was_edited, confidence))

        # Cập nhật hoặc thêm ánh xạ học được vào từ điển cá nhân
        clean_raw = raw_input.strip().lower()
        clean_final = final_output.strip()
        if clean_raw and clean_final and clean_raw != clean_final.lower():
            cursor.execute("""
                INSERT INTO mispronounced_mappings (profile_id, spoken_word, corrected_word, frequency, last_used)
                VALUES (?, ?, ?, 1, CURRENT_TIMESTAMP)
                ON CONFLICT(profile_id, spoken_word) DO UPDATE SET
                    corrected_word = excluded.corrected_word,
                    frequency = mispronounced_mappings.frequency + 1,
                    last_used = CURRENT_TIMESTAMP
            """, (profile_id, clean_raw, clean_final))

        conn.commit()


def get_analytics(profile_id: int) -> Dict[str, Any]:
    """Tính toán thống kê hiệu suất nhận diện cho màn hình Dashboard."""
    with get_connection() as conn:
        cursor = conn.cursor()
        # Tổng lượt giao tiếp
        cursor.execute("SELECT COUNT(*) as total FROM feedback_logs WHERE profile_id = ?", (profile_id,))
        total_interactions = cursor.fetchone()["total"]

        # Số lần chính xác ngay (không cần sửa)
        cursor.execute("SELECT COUNT(*) as exact FROM feedback_logs WHERE profile_id = ? AND was_edited = 0", (profile_id,))
        exact_matches = cursor.fetchone()["exact"]

        # Độ chính xác trung bình
        accuracy_rate = (exact_matches / total_interactions * 100) if total_interactions > 0 else 100.0

        # Điểm tin cậy trung bình
        cursor.execute("SELECT AVG(confidence_score) as avg_conf FROM feedback_logs WHERE profile_id = ?", (profile_id,))
        avg_conf = cursor.fetchone()["avg_conf"] or 90.0

        # Số lượng mẫu câu trong hồ sơ
        cursor.execute("SELECT COUNT(*) as count FROM profile_phrases WHERE profile_id = ?", (profile_id,))
        phrases_count = cursor.fetchone()["count"]

        # Số lượng từ vựng biến âm đã học
        cursor.execute("SELECT COUNT(*) as count FROM mispronounced_mappings WHERE profile_id = ?", (profile_id,))
        learned_words_count = cursor.fetchone()["count"]

        # Tổng số lần áp dụng/học biến âm (tổng tần suất)
        cursor.execute("SELECT COALESCE(SUM(frequency), 0) as total_freq FROM mispronounced_mappings WHERE profile_id = ?", (profile_id,))
        total_mapping_hits = cursor.fetchone()["total_freq"]

        # 20 log gần nhất
        cursor.execute("""
            SELECT raw_input, matched_output, final_output, was_edited, confidence_score, created_at
            FROM feedback_logs
            WHERE profile_id = ?
            ORDER BY id DESC LIMIT 20
        """, (profile_id,))
        recent_logs = [dict(row) for row in cursor.fetchall()]

        return {
            "total_interactions": total_interactions,
            "exact_matches": exact_matches,
            "accuracy_rate": round(accuracy_rate, 1),
            "avg_confidence": round(avg_conf, 1),
            "phrases_count": phrases_count,
            "learned_words_count": learned_words_count,
            "total_mapping_hits": total_mapping_hits,
            "recent_logs": recent_logs
        }


# Tự động khởi tạo DB khi module được load
init_db()

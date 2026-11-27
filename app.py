"""
SPEAK EASY AI - Giao diện Web Ứng dụng Trợ lý Giao tiếp Thông minh
Hỗ trợ người gặp khó khăn về phát âm (nói ngọng, biến âm, phục hồi sau tai biến) giao tiếp tự tin.
"""

import html
import os
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

import database
import voice_engine

# --- Cấu hình trang Streamlit ---
st.set_page_config(
    page_title="SPEAK EASY AI - Trợ lý Giao tiếp Thông minh",
    page_icon="🗣️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Khai báo Component Micro Hai Chiều (Web Speech API -> Python) ---
_MIC_COMPONENT_DIR = os.path.join(os.path.dirname(__file__), "mic_component")
speech_mic = components.declare_component("speech_mic", path=_MIC_COMPONENT_DIR)


# --- CSS Nâng cao (Accessibility-first & Responsive Mobile/Desktop) ---
st.markdown(
    """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    /* Hero Banner */
    .hero-container {
        background: linear-gradient(135deg, #0f4c81 0%, #1e3c72 55%, #2a5298 100%);
        padding: 20px 26px;
        border-radius: 16px;
        color: #ffffff;
        margin-bottom: 18px;
        box-shadow: 0 8px 24px rgba(15, 76, 129, 0.16);
    }
    .hero-header-row {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 10px;
        margin-bottom: 6px;
    }
    .hero-title {
        font-size: clamp(1.45rem, 2.6vw, 2.05rem);
        font-weight: 800;
        letter-spacing: -0.4px;
        line-height: 1.2;
        margin: 0;
    }
    .hero-subtitle {
        font-size: clamp(0.92rem, 1.3vw, 1.03rem);
        opacity: 0.93;
        font-weight: 400;
        line-height: 1.5;
        margin: 0;
    }
    .badge-pill {
        display: inline-block;
        background: rgba(255, 255, 255, 0.18);
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 700;
        border: 1px solid rgba(255, 255, 255, 0.28);
        white-space: nowrap;
    }

    /* 4-Step Responsive Grid (Demo Mode) */
    .steps-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 10px;
        margin-bottom: 18px;
    }
    .step-box {
        background: #f8fafc;
        border: 1px solid #dbeafe;
        border-radius: 12px;
        padding: 10px 12px;
        text-align: center;
    }
    .step-num {
        font-weight: 800;
        font-size: 0.95rem;
        color: #1d4ed8;
    }
    .step-label {
        font-size: 0.8rem;
        color: #475569;
        font-weight: 500;
        margin-top: 2px;
        line-height: 1.35;
    }

    /* Show & Speak Card (Hiển thị to rõ cho người đối diện) */
    .show-speak-card {
        background: linear-gradient(135deg, #ecfdf5 0%, #f0fdf4 100%);
        border: 2px solid #10b981;
        border-radius: 16px;
        padding: 18px 20px;
        margin: 8px 0 14px 0;
        box-shadow: 0 6px 18px rgba(16, 185, 129, 0.12);
    }
    .show-speak-label {
        font-size: 0.76rem;
        text-transform: uppercase;
        font-weight: 800;
        letter-spacing: 0.8px;
        color: #047857;
        margin-bottom: 6px;
    }
    .show-speak-text {
        font-size: clamp(1.35rem, 2.3vw, 1.85rem);
        font-weight: 800;
        color: #064e3b;
        line-height: 1.32;
        word-break: break-word;
    }

    /* Quick AAC Section */
    .section-kicker {
        font-size: 0.82rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.6px;
        color: #475569;
        margin-bottom: 6px;
    }

    /* Badges & Status */
    .conf-row {
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        gap: 8px;
        margin-bottom: 8px;
    }
    .conf-pill {
        color: #ffffff;
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 700;
        white-space: nowrap;
    }

    /* Phrase card in Tab 2 */
    .phrase-meta {
        font-size: 0.84rem;
        color: #475569;
        margin-top: 2px;
    }
    .cat-tag {
        display: inline-block;
        background: #eff6ff;
        color: #1d4ed8;
        border: 1px solid #bfdbfe;
        padding: 1px 8px;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 600;
        margin-right: 6px;
    }

    /* Ngăn cắt chữ (...) trên các nút bấm & tăng vùng chạm Accessibility */
    .stButton > button, .stDownloadButton > button {
        border-radius: 10px;
        font-weight: 600;
        min-height: 42px;
        height: auto !important;
        padding: 7px 12px !important;
        transition: all 0.18s ease;
    }
    .stButton > button p, .stDownloadButton > button p {
        white-space: normal !important;
        overflow-wrap: break-word !important;
        word-break: normal !important;
        line-height: 1.35 !important;
        text-align: center;
    }

    /* Tối ưu khoảng trống vùng nội dung chính để không bị bóp hẹp khi mở Sidebar */
    @media (min-width: 769px) {
        [data-testid="stMainBlockContainer"] {
            width: 100% !important;
            max-width: 100% !important;
            padding-top: 2rem !important;
            padding-left: 2.5rem !important;
            padding-right: 2.5rem !important;
        }
    }

    /* Thanh điều hướng 5 tab gọn trên 1 hàng ở Desktop */
    [data-testid="stSegmentedControl"] button {
        padding-left: 10px !important;
        padding-right: 10px !important;
        font-size: 0.88rem !important;
        white-space: nowrap !important;
    }

    /* Metric cards không bị cắt tiêu đề & delta */
    [data-testid="stMetricLabel"] p,
    [data-testid="stMetricDelta"] > div {
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: unset !important;
        line-height: 1.3 !important;
    }

    /* Responsive Mobile */
    @media (max-width: 768px) {
        .hero-container {
            padding: 16px 18px;
            border-radius: 14px;
        }
        .steps-grid {
            grid-template-columns: repeat(2, 1fr);
            gap: 8px;
        }
        .show-speak-card {
            padding: 14px 16px;
        }
    }
</style>
""",
    unsafe_allow_html=True,
)


# --- Helpers ---
def _avatar_svg(name: str, voice_gender: str) -> str:
    """Tạo avatar SVG nội tuyến (hoạt động 100% offline, khớp giới tính giọng đọc)."""
    parts = [p for p in (name or "U").strip().split() if p]
    initials = "".join(p[0].upper() for p in parts[:2]) or "SE"
    is_male = "NamMinh" in (voice_gender or "")
    bg_grad = ("#1d4ed8", "#0f766e") if is_male else ("#2563eb", "#7c3aed")
    return (
        '<div style="display:flex;align-items:center;gap:12px;margin-bottom:8px;">'
        '<svg width="56" height="56" viewBox="0 0 56 56" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Avatar">'
        '<defs><linearGradient id="avGrad" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{bg_grad[0]}"/>'
        f'<stop offset="100%" stop-color="{bg_grad[1]}"/>'
        '</linearGradient></defs>'
        '<circle cx="28" cy="28" r="27" fill="url(#avGrad)"/>'
        '<text x="50%" y="54%" dominant-baseline="middle" text-anchor="middle" '
        'fill="#ffffff" font-family="Plus Jakarta Sans, sans-serif" font-size="20" font-weight="800">'
        f'{html.escape(initials)}</text></svg>'
        f'<div><div style="font-weight:700;font-size:0.98rem;color:#0f172a;line-height:1.25;">{html.escape(name)}</div>'
        '<div style="font-size:0.78rem;color:#475569;margin-top:2px;">My Voice Profile</div></div></div>'
    )


def _clear_tab1_transient_state():
    """Xóa sạch trạng thái giao tiếp tạm thời khi chuyển hồ sơ hoặc làm lại."""
    st.session_state["input_box"] = ""
    st.session_state["confirm_edit_box"] = ""
    st.session_state.processed_result = None
    st.session_state.last_tts_audio = None
    st.session_state.quick_speak_text = ""


# --- Khởi tạo State ---
NAV_OPTIONS = [
    "🎙️ Giao tiếp",
    "📁 Hồ sơ",
    "🎯 Huấn luyện",
    "📊 Thống kê",
    "📑 Giới thiệu",
]

if "active_nav" not in st.session_state or st.session_state.active_nav not in NAV_OPTIONS:
    st.session_state.active_nav = NAV_OPTIONS[0]
if "input_box" not in st.session_state:
    st.session_state["input_box"] = ""
if "confirm_edit_box" not in st.session_state:
    st.session_state["confirm_edit_box"] = ""
if "processed_result" not in st.session_state:
    st.session_state.processed_result = None
if "last_tts_audio" not in st.session_state:
    st.session_state.last_tts_audio = None
if "quick_speak_text" not in st.session_state:
    st.session_state.quick_speak_text = ""
if "last_mic_id_tab1" not in st.session_state:
    st.session_state.last_mic_id_tab1 = None
if "tab2_audio" not in st.session_state:
    st.session_state.tab2_audio = None
if "tab2_audio_text" not in st.session_state:
    st.session_state.tab2_audio_text = ""
if "demo_mode" not in st.session_state:
    st.session_state.demo_mode = False

active_profile = database.get_active_profile()
if not active_profile:
    st.error("Chưa có hồ sơ hoạt động. Vui lòng kiểm tra cơ sở dữ liệu.")
    st.stop()


def run_matching(raw_text: str):
    """So khớp câu nói qua My Voice Profile và cập nhật đồng bộ kết quả."""
    clean = (raw_text or "").strip()
    if not clean:
        st.session_state.processed_result = None
        st.session_state["confirm_edit_box"] = ""
        st.session_state.quick_speak_text = ""
        st.session_state.last_tts_audio = None
        return

    res = voice_engine.match_personalized_phrase(clean, active_profile["id"])
    st.session_state.processed_result = res
    suggested = res["best_match"]["target_phrase"] if res["best_match"] else res["fallback_text"]
    st.session_state["confirm_edit_box"] = suggested
    st.session_state.quick_speak_text = ""
    st.session_state.last_tts_audio = None


def _on_select_demo(spoken_text: str):
    st.session_state["input_box"] = spoken_text
    run_matching(spoken_text)


def _on_select_candidate(phrase_text: str):
    st.session_state["confirm_edit_box"] = phrase_text
    st.session_state.last_tts_audio = None


def _on_quick_speak(phrase_row: dict, voice_id: str, speed_val: float):
    target = phrase_row["target_phrase"]
    st.session_state.quick_speak_text = target
    st.session_state["confirm_edit_box"] = target
    st.session_state.processed_result = None
    audio = voice_engine.synthesize_speech(target, speed=speed_val, voice=voice_id)
    st.session_state.last_tts_audio = audio
    database.increment_phrase_usage(phrase_row["id"])
    database.record_feedback(active_profile["id"], target, target, target, 100.0)


@st.dialog("📢 Hiển thị cho người đối diện", width="large")
def open_fullscreen_card(display_text: str, voice_id: str, speed_val: float):
    """Hộp thoại phóng to chữ tương phản cao để đưa cho người đối diện đọc tại nơi ồn ào."""
    st.markdown(
        '<div style="background:#0f172a;color:#f8fafc;padding:34px 24px;border-radius:18px;text-align:center;margin-bottom:16px;">'
        '<div style="font-size:0.85rem;text-transform:uppercase;letter-spacing:1.2px;color:#93c5fd;margin-bottom:10px;font-weight:700;">'
        'Nội dung muốn truyền đạt</div>'
        f'<div style="font-size:clamp(1.9rem,4.8vw,3rem);font-weight:800;line-height:1.25;color:#ffffff;word-break:break-word;">{html.escape(display_text)}</div>'
        '</div>',
        unsafe_allow_html=True,
    )
    if st.button("🔊 Phát lại âm thanh ngay", type="primary", use_container_width=True, key="dialog_replay_btn"):
        audio = voice_engine.synthesize_speech(display_text, speed=speed_val, voice=voice_id)
        st.audio(audio, format="audio/mp3", autoplay=True)


# --- Sidebar: Hồ sơ cá nhân & Cài đặt Giọng đọc ---
with st.sidebar:
    st.markdown("### 🗣️ Hồ sơ Giao tiếp")
    st.markdown(_avatar_svg(active_profile["name"], active_profile["voice_gender"]), unsafe_allow_html=True)
    st.caption(f"**Tình trạng:** {active_profile['condition_desc'] or 'Chưa cập nhật'}")

    # Chuyển đổi hoặc thêm hồ sơ
    all_profiles = database.get_all_profiles()
    if len(all_profiles) > 1:
        profile_map = {p["id"]: p["name"] for p in all_profiles}
        selected_pid = st.selectbox(
            "Chuyển hồ sơ:",
            options=list(profile_map.keys()),
            index=list(profile_map.keys()).index(active_profile["id"]),
            format_func=lambda pid: profile_map[pid],
            key="profile_switcher",
        )
        if selected_pid != active_profile["id"]:
            database.set_active_profile(selected_pid)
            _clear_tab1_transient_state()
            st.rerun()

    with st.expander("➕ Tạo hồ sơ mới", expanded=False):
        with st.form("create_profile_form", clear_on_submit=True):
            p_name = st.text_input("Tên người dùng:", placeholder="Ví dụ: Trần Minh B")
            p_cond = st.text_input("Đặc điểm phát âm:", placeholder="Ví dụ: Khó phát âm l/n, nói nhỏ")
            p_voice = st.selectbox(
                "Giọng đọc mặc định:",
                options=list(database.VOICE_OPTIONS.keys()),
                format_func=lambda k: database.VOICE_OPTIONS[k],
            )
            if st.form_submit_button("Tạo & kích hoạt", use_container_width=True):
                if p_name.strip():
                    database.create_profile(p_name, p_cond or "Hỗ trợ phát âm", p_voice, 1.0)
                    _clear_tab1_transient_state()
                    st.toast(f"Đã tạo hồ sơ {p_name.strip()}!")
                    st.rerun()
                else:
                    st.warning("Vui lòng nhập tên hồ sơ.")

    st.divider()

    st.markdown("#### ⚙️ Cài đặt Giọng đọc (TTS)")
    voice_keys = list(database.VOICE_OPTIONS.keys())
    cur_voice = active_profile["voice_gender"] if active_profile["voice_gender"] in voice_keys else voice_keys[0]
    voice_choice = st.selectbox(
        "Giọng đọc tiếng Việt:",
        options=voice_keys,
        index=voice_keys.index(cur_voice),
        format_func=lambda k: database.VOICE_OPTIONS[k],
        key="sidebar_voice_select",
    )
    voice_speed = st.slider(
        "Tốc độ giọng đọc:",
        min_value=0.7,
        max_value=1.3,
        value=float(active_profile["speech_speed"]),
        step=0.1,
        key="sidebar_speed_slider",
    )

    if voice_choice != active_profile["voice_gender"] or abs(voice_speed - float(active_profile["speech_speed"])) > 1e-6:
        database.update_profile_settings(
            active_profile["id"],
            voice_choice,
            voice_speed,
            active_profile["condition_desc"] or "",
        )
        active_profile["voice_gender"] = voice_choice
        active_profile["speech_speed"] = voice_speed
        st.toast("✅ Đã lưu cài đặt giọng đọc!")

    st.divider()

    analytics = database.get_analytics(active_profile["id"])
    st.markdown("#### 📈 Hiệu quả cá nhân")
    col_sb1, col_sb2 = st.columns(2)
    with col_sb1:
        st.metric("Chuẩn ngay", f"{analytics['accuracy_rate']}%")
    with col_sb2:
        st.metric("Từ đã học", analytics["learned_words_count"])

    st.divider()
    st.toggle(
        "🎓 Chế độ Demo & Thuyết trình",
        key="demo_mode",
        help="Bật để hiển thị quy trình 4 bước và mở sẵn các kịch bản câu nói ngọng mẫu phục vụ kiểm thử / giám khảo.",
    )


# --- Hero Banner ---
demo_badge_html = '<span class="badge-pill">CHẾ ĐỘ DEMO BẢNG A</span>' if st.session_state.demo_mode else ""
st.markdown(
    f'<div class="hero-container">'
    f'<div class="hero-header-row"><h1 class="hero-title">🗣️ SPEAK EASY AI</h1>{demo_badge_html}</div>'
    f'<p class="hero-subtitle">Trợ lý nhận diện giọng nói theo hồ sơ cá nhân và phát âm tiếng Việt rõ ràng tức thì.</p>'
    f'</div>',
    unsafe_allow_html=True,
)


# --- Thanh Điều hướng 5 Chức năng (Giữ nguyên Tab khi Rerun, Không tràn ngang) ---
selected_nav = st.segmented_control(
    "Điều hướng chức năng",
    options=NAV_OPTIONS,
    selection_mode="single",
    required=True,
    key="active_nav",
    label_visibility="collapsed",
    width="stretch",
)
active_nav = selected_nav or NAV_OPTIONS[0]


# ==============================================================================
# TAB 1: GIAO TIẾP TRỰC TIẾP (LIVE COMMUNICATION)
# ==============================================================================
if active_nav == NAV_OPTIONS[0]:
    if st.session_state.demo_mode:
        st.markdown(
            '<div class="steps-grid">'
            '<div class="step-box"><div class="step-num">1. THU ÂM</div><div class="step-label">Nói qua Micro hoặc chọn mẫu thử</div></div>'
            '<div class="step-box"><div class="step-num">2. SO KHỚP AI</div><div class="step-label">My Voice Profile & RapidFuzz</div></div>'
            '<div class="step-box"><div class="step-num">3. XÁC NHẬN</div><div class="step-label">Kiểm tra & tự học thích ứng</div></div>'
            '<div class="step-box"><div class="step-num">4. PHÁT LOA</div><div class="step-label">Giọng đọc rõ ràng & Hiển thị to</div></div>'
            '</div>',
            unsafe_allow_html=True,
        )

    # 1. Bảng Nói Nhanh 1 Chạm (Quick AAC Board)
    fav_phrases = database.get_favorite_phrases(active_profile["id"], limit=6)
    if fav_phrases:
        st.markdown('<div class="section-kicker">⚡ Nói nhanh 1 chạm (Câu yêu thích & khẩn cấp)</div>', unsafe_allow_html=True)
        aac_cols = st.columns(3)
        for idx, fav in enumerate(fav_phrases):
            with aac_cols[idx % 3]:
                st.button(
                    f"🔊 {fav['target_phrase']}",
                    key=f"quick_aac_{fav['id']}",
                    use_container_width=True,
                    on_click=_on_quick_speak,
                    args=(fav, voice_choice, voice_speed),
                )
        st.markdown("")

    # 2. Khu vực Giao tiếp Chính (2 Cột)
    col_input, col_result = st.columns([1, 1], gap="large")

    with col_input:
        st.markdown("#### 1. Nói hoặc nhập nội dung")

        # Micro tích hợp gửi thẳng kết quả về Python (không cần copy-paste)
        mic_val = speech_mic(
            button_label="🎙️ Bấm để nói (Tự nhận diện ngay)",
            idle_hint="Nói xong hệ thống sẽ tự điền và phân tích ngay",
            compact=False,
            key="tab1_speech_mic",
        )
        if mic_val and mic_val.get("id") != st.session_state.get("last_mic_id_tab1"):
            st.session_state.last_mic_id_tab1 = mic_val["id"]
            spoken_transcript = (mic_val.get("transcript") or "").strip()
            if spoken_transcript:
                st.session_state["input_box"] = spoken_transcript
                run_matching(spoken_transcript)

        user_input = st.text_input(
            "Hoặc gõ / chỉnh sửa câu bạn vừa nói:",
            placeholder="Ví dụ: 'xinh xào mội người', 'to tôi in mụt cốc nác'...",
            key="input_box",
            on_change=lambda: run_matching(st.session_state.get("input_box", "")),
        )

        col_act1, col_act2 = st.columns(2)
        with col_act1:
            st.button(
                "🔍 Phân tích câu nói",
                type="primary",
                use_container_width=True,
                key="process_btn",
                on_click=lambda: run_matching(st.session_state.get("input_box", "")),
            )
        with col_act2:
            st.button(
                "🔄 Xóa làm lại",
                use_container_width=True,
                key="clear_btn",
                on_click=_clear_tab1_transient_state,
            )

        # Kịch bản Demo nhanh gọn trong Expander (mở sẵn nếu bật Demo Mode)
        demo_presets = [
            ("To tôi in mụt cốc nác ấm", "Cho tôi xin một cốc nước ấm"),
            ("Xinh xào mội người", "Xin chào mọi người"),
            ("Tôi mún ngăng tơm gà", "Tôi muốn ăn cơm gà"),
            ("Nàm ơn gọi dúp tôi pác xĩ", "Làm ơn gọi giúp tôi bác sĩ"),
            ("Tín tìn dúp tôi nhé", "Tính tiền giúp tôi nhé"),
            ("To tôi đi về pến te", "Cho tôi đi về bến xe"),
        ]
        with st.expander("🧪 Thử nhanh kịch bản biến âm mẫu (Demo)", expanded=st.session_state.demo_mode):
            st.caption("Chọn một câu phát âm biến âm thực tế để kiểm tra tốc độ nhận diện:")
            preset_cols = st.columns(2)
            for i, (spoken_demo, _) in enumerate(demo_presets):
                with preset_cols[i % 2]:
                    st.button(
                        f'🗣️ "{spoken_demo}"',
                        key=f"demo_btn_{i}",
                        use_container_width=True,
                        on_click=_on_select_demo,
                        args=(spoken_demo,),
                    )

    with col_result:
        st.markdown("#### 2. Câu chuẩn gửi người đối diện")

        has_quick = bool(st.session_state.quick_speak_text)
        has_result = st.session_state.processed_result is not None

        if has_quick or has_result:
            # Show & Speak Card - Hiển thị chữ thật to rõ ràng
            preview_text = (
                st.session_state.get("confirm_edit_box")
                or st.session_state.quick_speak_text
                or ""
            )
            if preview_text:
                st.markdown(
                    '<div class="show-speak-card">'
                    '<div class="show-speak-label">📢 Đưa cho người đối diện xem hoặc bấm phát loa</div>'
                    f'<div class="show-speak-text">{html.escape(preview_text)}</div>'
                    '</div>',
                    unsafe_allow_html=True,
                )

                if st.button("🔍 Phóng to toàn màn hình (Nơi ồn ào)", use_container_width=True, key="fullscreen_btn"):
                    open_fullscreen_card(preview_text, voice_choice, voice_speed)

            if has_result:
                res = st.session_state.processed_result
                conf = res["confidence"]
                best = res["best_match"]
                replaced = res["replaced_tokens"]
                elapsed_ms = res.get("elapsed_ms", 0.0)

                if conf >= 85:
                    badge_color = "#059669"
                    badge_text = f"✨ Độ tin cậy cao: {conf}%"
                elif conf >= 60:
                    badge_color = "#d97706"
                    badge_text = f"⚠️ Độ tin cậy khá: {conf}%"
                else:
                    badge_color = "#475569"
                    badge_text = f"ℹ️ Nhận diện cơ bản: {conf}%"

                st.markdown(
                    '<div class="conf-row">'
                    f'<span style="font-weight:600;font-size:0.9rem;color:#334155;">Khớp hồ sơ trong {elapsed_ms} ms:</span>'
                    f'<span class="conf-pill" style="background:{badge_color};">{badge_text}</span>'
                    '</div>',
                    unsafe_allow_html=True,
                )

                if replaced:
                    st.success(f"🧩 **Đã tự sửa biến âm:** {', '.join(replaced)}")

                edit_text = st.text_input(
                    "Sửa nhanh nội dung chuẩn (nếu muốn điều chỉnh trước khi đọc):",
                    key="confirm_edit_box",
                )

                if res["candidates"]:
                    st.caption("Hoặc chọn nhanh một gợi ý khác:")
                    cand_cols = st.columns(min(len(res["candidates"]), 2))
                    for idx, cand in enumerate(res["candidates"]):
                        with cand_cols[idx % 2]:
                            st.button(
                                f"👉 {cand['target_phrase']} ({cand['confidence']}%)",
                                key=f"cand_btn_{idx}",
                                use_container_width=True,
                                on_click=_on_select_candidate,
                                args=(cand["target_phrase"],),
                            )

                st.markdown("---")

                col_speak, col_fav = st.columns([2.4, 1])
                with col_speak:
                    speak_btn = st.button("🔊 Phát giọng nói & Xác nhận", type="primary", use_container_width=True)
                with col_fav:
                    save_fav_btn = st.button("⭐ Yêu thích", use_container_width=True)

                if speak_btn:
                    final_phrase = (edit_text or "").strip()
                    if not final_phrase:
                        st.warning("Vui lòng nhập nội dung cần phát.")
                    else:
                        with st.spinner("Đang tạo giọng nói..."):
                            audio_bytes = voice_engine.synthesize_speech(
                                final_phrase,
                                speed=voice_speed,
                                voice=voice_choice,
                            )
                            st.session_state.last_tts_audio = audio_bytes
                            matched_str = best["target_phrase"] if best else res["fallback_text"]
                            database.record_feedback(
                                active_profile["id"],
                                user_input,
                                matched_str,
                                final_phrase,
                                conf,
                            )
                            if best:
                                database.increment_phrase_usage(best["phrase_id"])
                        st.success("✅ Đã phát âm thanh & ghi nhận vào hồ sơ!")

                if save_fav_btn:
                    final_phrase = (edit_text or "").strip()
                    if final_phrase:
                        status_fav = database.save_or_favorite_phrase(
                            active_profile["id"],
                            "Thường dùng",
                            final_phrase,
                            user_input,
                        )
                        if status_fav == "created":
                            st.success("⭐ Đã lưu vào Nói nhanh 1 chạm!")
                        else:
                            st.info("⭐ Câu này đã được đánh dấu Yêu thích trong Nói nhanh 1 chạm!")
                        st.rerun()

            if st.session_state.last_tts_audio:
                st.markdown("##### 📢 Âm thanh phát cho người đối diện:")
                st.audio(st.session_state.last_tts_audio, format="audio/mp3", autoplay=True)

        else:
            st.info(
                "👈 Bấm **Nói nhanh 1 chạm** phía trên, dùng **Micro** để nói trực tiếp, hoặc nhập câu cần truyền đạt ở cột bên trái."
            )


# ==============================================================================
# TAB 2: HỒ SƠ GIỌNG NÓI CÁ NHÂN (MY VOICE PROFILE)
# ==============================================================================
elif active_nav == NAV_OPTIONS[1]:
    st.markdown("### 📁 Hồ sơ Mẫu câu & Từ điển Cá nhân")
    st.write("Quản lý các câu giao tiếp quen thuộc, đánh dấu ⭐ để đưa lên bảng Nói nhanh 1 chạm, và theo dõi từ biến âm AI đã học.")

    col_t2_1, col_t2_2 = st.columns([1.65, 1], gap="large")

    with col_t2_1:
        st.markdown("#### 📑 Danh sách Mẫu câu")

        f_col1, f_col2 = st.columns([1.2, 1])
        with f_col1:
            search_kw = st.text_input(
                "Tìm nhanh mẫu câu:",
                placeholder="Nhập từ khóa câu chuẩn hoặc phát âm...",
                key="tab2_search_box",
            )
        with f_col2:
            filter_categories = ["Tất cả"] + database.CANONICAL_CATEGORIES
            selected_cat = st.selectbox("Lọc theo chủ đề:", filter_categories, key="tab2_cat_filter")

        if st.session_state.tab2_audio:
            st.info(f'🔊 Đang phát mẫu câu: **"{st.session_state.tab2_audio_text}"**')
            st.audio(st.session_state.tab2_audio, format="audio/mp3", autoplay=True)

        phrases = database.get_all_phrases(active_profile["id"], selected_cat)
        if search_kw.strip():
            kw = search_kw.strip().lower()
            phrases = [
                p
                for p in phrases
                if kw in p["target_phrase"].lower()
                or kw in (p["user_phonetic_input"] or "").lower()
                or kw in p["category"].lower()
            ]

        if phrases:
            for p in phrases:
                with st.container(border=True):
                    fav_icon = "⭐" if p["is_favorite"] else "📄"
                    phonetic_display = p["user_phonetic_input"] or "Chưa có mẫu biến âm"
                    st.markdown(f"**{fav_icon} {p['target_phrase']}**")
                    st.markdown(
                        f'<div class="phrase-meta"><span class="cat-tag">{html.escape(p["category"])}</span>'
                        f'Phát âm: <i>"{html.escape(phonetic_display)}"</i> • Dùng {p["usage_count"]} lần</div>',
                        unsafe_allow_html=True,
                    )
                    act_c1, act_c2, act_c3 = st.columns([1.25, 1.15, 0.95], gap="small")
                    with act_c1:
                        star_lbl = "★ Đã ghim" if p["is_favorite"] else "☆ Ghim nhanh"
                        if st.button(
                            star_lbl,
                            key=f"fav_p_{p['id']}",
                            help="Bật/tắt đưa lên bảng Nói nhanh 1 chạm",
                            use_container_width=True,
                        ):
                            database.toggle_favorite_phrase(p["id"])
                            st.rerun()
                    with act_c2:
                        if st.button("🔊 Nghe", key=f"speak_p_{p['id']}", use_container_width=True):
                            audio = voice_engine.synthesize_speech(
                                p["target_phrase"],
                                speed=voice_speed,
                                voice=voice_choice,
                            )
                            st.session_state.tab2_audio = audio
                            st.session_state.tab2_audio_text = p["target_phrase"]
                            st.rerun()
                    with act_c3:
                        if st.button("🗑️ Xóa", key=f"del_p_{p['id']}", help="Xóa mẫu câu", use_container_width=True):
                            database.delete_phrase(p["id"])
                            st.toast("Đã xóa mẫu câu.")
                            st.rerun()
        else:
            st.info("Không tìm thấy mẫu câu nào phù hợp với bộ lọc hiện tại.")

    with col_t2_2:
        st.markdown("#### ➕ Thêm Mẫu câu Mới")
        with st.form("add_phrase_form", clear_on_submit=True):
            new_cat = st.selectbox("Chủ đề:", database.CANONICAL_CATEGORIES)
            new_target = st.text_input("Câu chuẩn tiếng Việt:", placeholder="Ví dụ: Tôi muốn uống nước cam")
            new_phonetic = st.text_input(
                "Cách bạn thường phát âm (hoặc máy nghe nhầm):",
                placeholder="Ví dụ: tôi mún uốn nác tam",
            )
            new_fav = st.checkbox("Ghim vào Nói nhanh 1 chạm (⭐)", value=False)
            submit_phrase = st.form_submit_button("Lưu vào Hồ sơ", type="primary", use_container_width=True)

            if submit_phrase:
                if new_target.strip():
                    database.add_phrase(
                        active_profile["id"],
                        new_cat,
                        new_target.strip(),
                        new_phonetic.strip(),
                        is_favorite=1 if new_fav else 0,
                    )
                    st.toast("✅ Đã thêm mẫu câu mới!")
                    st.rerun()
                else:
                    st.warning("Vui lòng nhập câu chuẩn tiếng Việt.")

        st.markdown("---")
        st.markdown("#### 🧩 Từ điển Biến âm đã học")
        mappings = database.get_mispronounced_mappings(active_profile["id"])
        if mappings:
            mapping_data = [
                {
                    "Phát âm thô": m["spoken_word"],
                    "Từ chuẩn": m["corrected_word"],
                    "Số lần": m["frequency"],
                }
                for m in mappings[:15]
            ]
            st.dataframe(pd.DataFrame(mapping_data), use_container_width=True, hide_index=True)

            with st.expander("🧹 Quản lý / Xóa từ biến âm nhầm"):
                map_labels = {
                    m["id"]: f"'{m['spoken_word']}' ➔ '{m['corrected_word']}' ({m['frequency']} lần)"
                    for m in mappings
                }
                del_map_id = st.selectbox(
                    "Chọn ánh xạ cần xóa:",
                    options=list(map_labels.keys()),
                    format_func=lambda mid: map_labels[mid],
                    key="del_mapping_select",
                )
                if st.button("🗑️ Xóa ánh xạ đã chọn", use_container_width=True, key="del_mapping_btn"):
                    database.delete_mapping(del_map_id)
                    st.toast("Đã xóa khỏi từ điển biến âm.")
                    st.rerun()
        else:
            st.caption("Chưa có từ ngữ biến âm nào được lưu.")


# ==============================================================================
# TAB 3: HUẤN LUYỆN & HIỆU CHUẨN MẪU CÂU (VOICE CALIBRATION)
# ==============================================================================
elif active_nav == NAV_OPTIONS[2]:
    st.markdown("### 🎯 Huấn luyện & Hiệu chuẩn Giọng nói")
    st.write("Hãy bấm Micro đọc to các câu cơ bản bên dưới (hoặc nhập cách máy nghe được) để hệ thống ghi nhớ đặc điểm phát âm riêng của bạn.")

    calibration_tasks = [
        {
            "id": 1,
            "text": "Xin chào mọi người",
            "cat": "Chào hỏi",
            "hint": "Đọc tự nhiên để hệ thống ghi nhớ cách phát âm phụ âm đầu x/s hoặc l/n.",
            "placeholder": "Ví dụ: xinh xào mội người",
        },
        {
            "id": 2,
            "text": "Cho tôi xin một cốc nước ấm",
            "cat": "Ăn uống",
            "hint": "Tập trung vào cụm 'cho tôi' và 'cốc nước'.",
            "placeholder": "Ví dụ: to tôi in mụt cốc nác ấm",
        },
        {
            "id": 3,
            "text": "Làm ơn gọi giúp tôi bác sĩ",
            "cat": "Y tế & Khẩn cấp",
            "hint": "Mẫu câu quan trọng khi cần hỗ trợ y tế khẩn cấp.",
            "placeholder": "Ví dụ: nàm ơn gọi dúp tôi pác xĩ",
        },
        {
            "id": 4,
            "text": "Tôi tên là An, rất vui được gặp bạn",
            "cat": "Chào hỏi",
            "hint": "Mẫu câu giới thiệu bản thân khi gặp người mới.",
            "placeholder": "Ví dụ: tôi teng nà ang, rắt vui đực gập pạn",
        },
        {
            "id": 5,
            "text": "Tính tiền giúp tôi nhé",
            "cat": "Ăn uống",
            "hint": "Dùng thường xuyên khi đi ăn uống hoặc mua sắm.",
            "placeholder": "Ví dụ: tín tìn dúp tôi nhé",
        },
    ]

    existing_phrases = database.get_all_phrases(active_profile["id"])
    calibrated_targets = {
        p["target_phrase"].strip().lower()
        for p in existing_phrases
        if (p.get("user_phonetic_input") or "").strip()
    }
    done_count = sum(1 for item in calibration_tasks if item["text"].strip().lower() in calibrated_targets)
    st.progress(done_count / len(calibration_tasks), text=f"Tiến độ hiệu chuẩn: {done_count}/{len(calibration_tasks)} mẫu câu cơ bản đã có dữ liệu phát âm")

    for item in calibration_tasks:
        is_done = item["text"].strip().lower() in calibrated_targets
        status_tag = "✅ Đã có mẫu" if is_done else "⏳ Chưa thu mẫu"
        with st.expander(f"Mẫu #{item['id']}: {item['text']} ({item['cat']}) — {status_tag}", expanded=True):
            st.caption(f"💡 {item['hint']}")

            col_mic_c, col_in_c, col_btn_c = st.columns([1.2, 2.2, 0.9], gap="medium")
            input_key = f"calib_input_{item['id']}"
            mic_seen_key = f"calib_mic_seen_{item['id']}"

            with col_mic_c:
                c_mic_val = speech_mic(
                    button_label="🎙️ Đọc mẫu câu này",
                    idle_hint="Nói để tự điền vào ô bên cạnh",
                    compact=True,
                    key=f"calib_mic_{item['id']}",
                )
                if c_mic_val and c_mic_val.get("id") != st.session_state.get(mic_seen_key):
                    st.session_state[mic_seen_key] = c_mic_val["id"]
                    c_spoken = (c_mic_val.get("transcript") or "").strip()
                    if c_spoken:
                        st.session_state[input_key] = c_spoken

            with col_in_c:
                spoken_input = st.text_input(
                    f"Cách máy nhận diện khi bạn đọc câu #{item['id']}:",
                    key=input_key,
                    placeholder=item["placeholder"],
                )

            with col_btn_c:
                st.markdown("<div style='height:26px;'></div>", unsafe_allow_html=True)
                if st.button("💾 Lưu mẫu", key=f"calib_save_{item['id']}", type="primary", use_container_width=True):
                    if spoken_input.strip():
                        database.save_or_favorite_phrase(
                            active_profile["id"],
                            item["cat"],
                            item["text"],
                            spoken_input.strip(),
                        )
                        st.toast(f"✅ Đã lưu mẫu hiệu chuẩn cho: {item['text']}")
                        st.rerun()
                    else:
                        st.warning("Vui lòng bấm Micro đọc hoặc nhập cách phát âm trước khi lưu.")


# ==============================================================================
# TAB 4: THỐNG KÊ & BÁO CÁO (ANALYTICS & FEEDBACK LOGS)
# ==============================================================================
elif active_nav == NAV_OPTIONS[3]:
    st.markdown("### 📊 Thống kê Hoạt động & Tiến trình Học thích ứng")
    st.write("Theo dõi độ chính xác thực tế và những cụm từ biến âm hệ thống đã học từ phản hồi của bạn.")

    stats = database.get_analytics(active_profile["id"])
    edited_count = max(0, stats["total_interactions"] - stats["exact_matches"])

    col_kpi1, col_kpi2, col_kpi3, col_kpi4 = st.columns(4)
    with col_kpi1:
        st.metric("Lượt giao tiếp", stats["total_interactions"], delta=f"{stats['phrases_count']} mẫu câu", delta_color="off")
    with col_kpi2:
        st.metric("Tỉ lệ chuẩn ngay", f"{stats['accuracy_rate']}%", delta=f"{stats['exact_matches']}/{stats['total_interactions']} lượt đúng", delta_color="normal")
    with col_kpi3:
        st.metric("Tin cậy AI trung bình", f"{stats['avg_confidence']}%", delta=f"{edited_count} lượt sửa tay", delta_color="off")
    with col_kpi4:
        st.metric("Biến âm đã học", stats["learned_words_count"], delta=f"{stats['total_mapping_hits']} lượt dùng", delta_color="normal")

    st.markdown("---")

    st.markdown("#### 📜 Lịch sử Giao tiếp & Tự học gần đây")
    if stats["recent_logs"]:
        df_logs = pd.DataFrame(stats["recent_logs"])
        df_logs["Thời gian"] = pd.to_datetime(df_logs["created_at"], errors="coerce").dt.strftime("%d/%m %H:%M").fillna(df_logs["created_at"])
        df_logs["Trạng thái"] = df_logs["was_edited"].apply(lambda x: "✏️ Đã sửa" if x else "✅ Chuẩn")
        df_logs = df_logs.rename(
            columns={
                "raw_input": "Nói thô",
                "matched_output": "AI Gợi ý",
                "final_output": "Câu chuẩn",
                "confidence_score": "Tin cậy",
            }
        )
        st.dataframe(
            df_logs[["Thời gian", "Nói thô", "AI Gợi ý", "Câu chuẩn", "Tin cậy", "Trạng thái"]],
            use_container_width=True,
            hide_index=True,
            column_config={
                "Thời gian": st.column_config.TextColumn("Thời gian", width="small"),
                "Nói thô": st.column_config.TextColumn("Nói thô", width="medium"),
                "AI Gợi ý": st.column_config.TextColumn("AI Gợi ý", width="medium"),
                "Câu chuẩn": st.column_config.TextColumn("Câu chuẩn", width="medium"),
                "Tin cậy": st.column_config.NumberColumn("Tin cậy", format="%.1f%%", width="small"),
                "Trạng thái": st.column_config.TextColumn("Trạng thái", width="small"),
            },
        )
    else:
        st.info("Chưa có lịch sử giao tiếp nào.")

    st.markdown("---")
    col_chart1, col_chart2 = st.columns(2, gap="large")
    with col_chart1:
        st.markdown("#### 🎯 Phân bổ Mẫu câu theo Chủ đề")
        all_p = database.get_all_phrases(active_profile["id"])
        if all_p:
            df_p = pd.DataFrame(all_p)
            cat_counts = df_p["category"].value_counts().reset_index()
            cat_counts.columns = ["Chủ đề", "Số lượng"]
            st.bar_chart(cat_counts.set_index("Chủ đề"))
        else:
            st.caption("Chưa có mẫu câu.")

    with col_chart2:
        st.markdown("#### 🧩 Top Biến âm Hệ thống Áp dụng Nhiều nhất")
        mappings = database.get_mispronounced_mappings(active_profile["id"])
        if mappings:
            top_m = mappings[:8]
            df_m = pd.DataFrame(
                [{"Cặp biến âm": f"{m['spoken_word']} → {m['corrected_word']}", "Số lần": m["frequency"]} for m in top_m]
            )
            st.bar_chart(df_m.set_index("Cặp biến âm"))
        else:
            st.caption("Chưa có dữ liệu biến âm.")


# ==============================================================================
# TAB 5: GIỚI THIỆU & TÀI LIỆU DỰ ÁN
# ==============================================================================
elif active_nav == NAV_OPTIONS[4]:
    st.markdown("### 📑 Giới thiệu Dự án & Hồ sơ Thuyết minh Bảng A")
    st.write("Tổng quan giải pháp, điểm nổi bật và tài liệu thuyết minh đầy đủ để xem trực tiếp hoặc tải về.")

    usp_cols = st.columns(3)
    with usp_cols[0]:
        st.info("**1. My Voice Profile (< 5ms)**\n\nTầng thích ứng cá nhân RapidFuzz không cần GPU hay huấn luyện lại toàn bộ mô hình ASR.")
    with usp_cols[1]:
        st.success("**2. Active Feedback Loop**\n\nChỉ cần chỉnh sửa 1 lần, từ điển biến âm tự động ghi nhớ và áp dụng ngay cho các lần sau.")
    with usp_cols[2]:
        st.warning("**3. Accessibility First**\n\nNói nhanh 1 chạm, thu âm tự điền, giọng đọc Edge-TTS Nam/Nữ tự nhiên và phóng to chữ toàn màn hình.")

    st.markdown("---")
    base_dir = os.path.dirname(__file__)
    doc_files = [
        ("📄 Thuyết minh Đề tài Bảng A", "THUYET_MINH_DU_AN_BANG_A.md", "Tải Thuyết minh (.md)"),
        ("🎤 Kịch bản Pitching & Q&A Giám khảo", "KICH_BAN_PITCHING_VA_DEMO.md", "Tải Kịch bản Pitching (.md)"),
    ]

    doc_cols = st.columns(2, gap="large")
    for idx, (title, fname, btn_label) in enumerate(doc_files):
        fpath = os.path.join(base_dir, fname)
        with doc_cols[idx]:
            st.markdown(f"#### {title}")
            st.caption(f"Tệp nguồn: `{fname}`")
            if os.path.exists(fpath):
                with open(fpath, "r", encoding="utf-8") as f:
                    doc_content = f.read()
                st.download_button(
                    label=f"⬇️ {btn_label}",
                    data=doc_content,
                    file_name=fname,
                    mime="text/markdown",
                    use_container_width=True,
                    key=f"dl_doc_{idx}",
                )
                with st.expander(f"👀 Đọc trực tiếp tài liệu #{idx + 1}", expanded=False):
                    st.markdown(doc_content)
            else:
                st.warning(f"Không tìm thấy tệp `{fname}` trong thư mục dự án.")

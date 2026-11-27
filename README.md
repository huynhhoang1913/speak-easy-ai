# SPEAK EASY AI - Ứng dụng Trợ lý Giao tiếp Thông minh (BẢNG A)

> **Dự án tham dự cuộc thi sáng tạo ý tưởng ứng dụng AI & Phần mềm (Bảng A)**  
> **Lĩnh vực:** Ứng dụng hỗ trợ cộng đồng, trợ lý ảo và công nghệ trợ năng (Assistive AI).

---

## 🌟 1. Giới thiệu Dự án
**SPEAK EASY AI** là ứng dụng web thông minh giúp người gặp rào cản về giọng nói (nói ngọng bẩm sinh, biến âm ngữ âm, bệnh nhân sau tai biến/tai nạn) có thể giao tiếp dễ dàng, tự tin với mọi người xung quanh trong đời sống thường ngày.

### Điểm nổi bật:
- **MY VOICE PROFILE (Hồ sơ giọng nói cá nhân):** Hệ thống lưu trữ các mẫu nhận diện và câu nói thực tế của người dùng, dùng thuật toán **RapidFuzz** so khớp thông minh mà không cần huấn luyện lại toàn bộ mô hình AI cồng kềnh.
- **Active Feedback Loop:** Càng dùng càng thông minh! Mỗi lần người dùng xác nhận hoặc sửa một từ, hệ thống tự động ghi nhớ và nhận diện chuẩn xác 100% cho các lần sau.
- **Phát âm Text-to-Speech (TTS):** Chuyển đổi văn bản đã xác nhận thành âm thanh tiếng Việt trong trẻo, tự nhiên để người đối diện nghe hiểu tức thì.

---

## 📁 2. Cấu trúc Thư mục Dự án

```
d:\Ý tưởng\
├── app.py                      # Giao diện chính Streamlit (Giao tiếp, Profile, Thống kê)
├── database.py                 # Module quản lý SQLite (Profiles, Phrases, Feedbacks, Mappings)
├── voice_engine.py             # Bộ máy AI so khớp RapidFuzz & Tổng hợp giọng nói TTS
├── speakeasy.db                # Cơ sở dữ liệu SQLite cục bộ (an toàn & offline)
├── requirements.txt            # Danh sách thư viện Python cần thiết
├── run_app.bat                 # File kích hoạt 1-click chạy ngay ứng dụng
├── THUET_MINH_DU_AN_BANG_A.md  # Hồ sơ thuyết minh đề tài chuẩn dự thi Bảng A
├── KICH_BAN_PITCHING_VA_DEMO.md# Kịch bản thuyết trình 3-5 phút & Bộ Q&A Giám khảo
├── PROMPT_LOGS.md              # Bảng Nhật ký Prompting AI (Minh chứng phát triển dự án)
└── README.md                   # Hướng dẫn chi tiết dự án
```

---

## 🚀 3. Hướng dẫn Khởi chạy Ứng dụng

### Cách 1: Chạy bằng file `run_app.bat` (Khuyên dùng)
- Nhấp đúp chuột vào file `run_app.bat`.
- Trình duyệt web sẽ tự động mở tại địa chỉ: `http://localhost:8501`.

### Cách 2: Chạy bằng dòng lệnh PowerShell / Terminal
```bash
# Di chuyển vào thư mục dự án
cd "d:\Ý tưởng"

# Kích hoạt ứng dụng Streamlit
python -m streamlit run app.py
```

---

## 🎬 4. Hướng dẫn Demo trước Hội đồng Giám khảo

1. **Bước 1:** Mở Tab `🎙️ Giao tiếp Trực tiếp`.
2. **Bước 2:** Nhấn vào một trong các nút Kịch bản biến âm nhanh:
   - *"To tôi in mụt cốc nác ấm"*
   - *"Xinh xào mội người"*
   - *"Tôi mún ngăng tơm gà"*
3. **Bước 3:** Quan sát AI xử lý:
   - Hệ thống tự động thay thế biến âm cá nhân (`'to tôi' ➔ 'cho tôi'`, `'mụt cốc nác' ➔ 'một cốc nước'`).
   - Đề xuất câu chuẩn: *"Cho tôi xin một cốc nước ấm"* với độ tin cậy 100%.
4. **Bước 4:** Nhấn nút **"🔊 XÁC NHẬN & PHÁT GIỌNG NÓI"**:
   - Âm thanh tiếng Việt chuẩn phát ra loa ngay lập tức.
   - Hệ thống ghi nhận phản hồi và tăng điểm tin cậy cho hồ sơ.
5. **Bước 5:** Mở Tab `📊 Thống kê & Báo cáo` để chỉ cho Giám khảo thấy biểu đồ và nhật ký học thích ứng (Feedback Loop).

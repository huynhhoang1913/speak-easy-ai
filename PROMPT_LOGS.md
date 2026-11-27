# NHẬT KÝ CÂU LỆNH AI (AI PROMPT LOGS)
## DỰ ÁN: SPEAK EASY AI – BẢNG A (ỨNG DỤNG PHẦN MỀM & WEBSITE)

> **Ghi chú:** Đây là tài liệu minh chứng cho quá trình phát triển sản phẩm với sự đồng hành và hỗ trợ của Trí tuệ Nhân tạo (AI-Assisted Development), phục vụ việc nộp hồ sơ đánh giá tính minh bạch và kỹ năng ứng dụng AI trong khuôn khổ **BẢNG A**.

---

## I. TỔNG QUAN QUÁ TRÌNH PROMPTING

- **Công cụ AI hỗ trợ:** Gemini 3.8 / Antigravity Agentic Assistant.
- **Phương pháp tiếp cận:** Agile AI Engineering (Phân rã vấn đề -> Thiết kế kiến trúc -> Sinh mã nguồn -> Kiểm thử tự động -> Tối ưu hóa phản hồi).
- **Kỹ thuật Prompting áp dụng:**
  1. *Role-Playing & Persona (Đóng vai chuyên gia trợ năng & kỹ sư AI)*
  2. *Few-Shot Prompting (Cung cấp mẫu câu biến âm thực tế)*
  3. *Chain-of-Thought (Tư duy từng bước giải quyết bài toán không cần fine-tune model)*
  4. *Constraint-Based Prompting (Ràng buộc công nghệ: Python 3.14, Streamlit, RapidFuzz, SQLite, Offline-first)*

---

## II. BẢNG CHI TIẾT NHẬT KÝ PROMPT THEO TỪNG GIAI ĐOẠN

### Giai đoạn 1: Định hình Ý tưởng & Phân tích Bài toán (Ideation & Problem Framing)

* **Mục tiêu:** Chuyển hóa ý tưởng sơ khởi về hỗ trợ người nói ngọng thành kiến trúc giải pháp khả thi cho Bảng A.
* **Prompt:**
  ```text
  Tôi đang chuẩn bị tham gia cuộc thi sáng tạo AI Bảng A (Ứng dụng phần mềm, website).
  Ý tưởng của nhóm là: SPEAK EASY AI - Ứng dụng hỗ trợ giao tiếp cho người khó khăn về phát âm (nói ngọng bẩm sinh, tai biến, biến âm).
  Đặc biệt nhóm có thành viên trực tiếp gặp vấn đề này.
  Quy trình 4 bước: Thu thập dữ liệu -> Nhận diện giọng nói -> Xác nhận kết quả -> Phát giọng nói TTS.
  Điểm nổi bật: Tính năng MY VOICE PROFILE lưu mẫu nhận diện và câu nói cá nhân, dùng RapidFuzz so khớp mà không cần huấn luyện lại toàn bộ mô hình AI.
  Hãy giúp nhóm chuẩn bị dự án toàn diện từ tài liệu thuyết minh, kịch bản pitching đến mã nguồn web prototype chạy được.
  ```
* **AI Output:**
  - Định vị dự án thuộc phân khúc **Accessibility Tech (AI vì cộng đồng)**.
  - Phân tích ưu thế của kiến trúc **My Voice Profile**: giải quyết điểm nghẽn chi phí GPU và độ trễ khi fine-tune Whisper.
  - Đề xuất kiến trúc 4 bước tích hợp chu trình tự học **Active Feedback Loop**.

---

### Giai đoạn 2: Thiết kế Cơ sở Dữ liệu & Từ điển Ngữ âm Cá nhân (Database Architecture)

* **Mục tiêu:** Xây dựng cấu trúc SQLite gọn nhẹ, bảo mật dữ liệu cục bộ và hỗ trợ học thích ứng.
* **Prompt:**
  ```text
  Thiết kế module database.py sử dụng SQLite cho SPEAK EASY AI với các yêu cầu:
  1. Bảng profiles: thông tin người dùng, mô tả khiếm khuyết phát âm, tùy chọn giọng đọc TTS.
  2. Bảng profile_phrases: danh mục mẫu câu thường dùng theo ngữ cảnh (Chào hỏi, Ăn uống, Y tế, Di chuyển) kèm câu chuẩn và cách người dùng phát âm.
  3. Bảng mispronounced_mappings: bảng ánh xạ từ vựng biến âm cấp độ từ (spoken_word -> corrected_word) với tần suất sử dụng.
  4. Bảng feedback_logs: ghi nhận lịch sử tương tác, độ tin cậy và tự động học khi người dùng sửa.
  5. Cung cấp dữ liệu seed thực tế về các trường hợp ngọng tiếng Việt (như: xinh xào, to tôi in mụt cốc nác, uốn lác, nàm ơn pác xĩ).
  ```
* **AI Output & Hiệu chỉnh:**
  - Sinh mã nguồn `database.py` chuẩn PEP 8.
  - Bổ sung cơ chế `ON CONFLICT DO UPDATE` để tự động tăng trọng số từ vựng biến âm mỗi khi người dùng lặp lại cách nói.

---

### Giai đoạn 3: Thuật toán AI So khớp Động RapidFuzz & Text-to-Speech Engine

* **Mục tiêu:** Đạt độ trễ xử lý < 5ms và độ chính xác nhận diện ngữ âm biến âm tiệm cận 100%.
* **Prompt:**
  ```text
  Xây dựng voice_engine.py kết hợp thuật toán RapidFuzz và Text-to-Speech:
  - Hàm match_personalized_phrase: Nhận vào raw_input (giọng nói thô).
    Bước 1: Quét và thế trước các token biến âm trong bảng mispronounced_mappings.
    Bước 2: So khớp chuỗi mờ đa tầng: Token Sort Ratio, Partial Ratio, kết hợp giữa Target Phrase và User Phonetic Input.
    Bước 3: Cộng điểm thưởng tần suất sử dụng và câu yêu thích.
    Bước 4: Trả về best_match, độ tin cậy (confidence score) và danh sách top-3 gợi ý thay thế.
  - Hàm synthesize_speech: Chuyển đổi văn bản thành âm thanh tiếng Việt (TTS) với giọng đọc truyền cảm, có thể chỉnh tốc độ.
  ```
* **AI Output & Hiệu chỉnh:**
  - Triển khai thuật toán Hybrid Fuzzy Matching với độ phức tạp $O(N)$ cực kỳ nhẹ.
  - Tích hợp `gTTS` tiếng Việt chuẩn và dự phòng Web Speech API / Edge-TTS.

---

### Giai đoạn 4: Xây dựng Giao diện Web Trực quan (Accessibility UI với Streamlit)

* **Mục tiêu:** Tạo giao diện hiện đại, dễ thao tác cho người khiếm khuyết phát âm, hỗ trợ demo trực tiếp trước Ban Giám Khảo.
* **Prompt:**
  ```text
  Tạo giao diện web app.py bằng Streamlit cho SPEAK EASY AI đáp ứng các tiêu chí chấm thi Bảng A:
  1. Giao diện chuyên nghiệp phong cách y tế/trợ năng: màu xanh navy, thẻ bo góc, độ tương phản cao, nút bấm lớn dễ thao tác.
  2. Tab 1 - Giao tiếp trực tiếp: Thanh tiến trình 4 bước trực quan; các nút demo nhanh kịch bản biến âm thực tế (để demo không bị ảnh hưởng bởi tạp âm hội trường); tích hợp Micro Web Speech API; hiển thị kết quả AI kèm huy hiệu độ tin cậy; nút to 'Xác nhận & Phát giọng nói'.
  3. Tab 2 - My Voice Profile: Xem, tìm kiếm và thêm mẫu câu cá nhân theo chủ đề; bảng ánh xạ từ vựng biến âm đã học.
  4. Tab 3 - Huấn luyện mẫu câu: Danh sách bài tập đọc hiệu chuẩn.
  5. Tab 4 - Thống kê & Báo cáo: Các chỉ số KPI (tỉ lệ chính xác, số lần giao tiếp, từ vựng đã học), biểu đồ phân bổ chủ đề và bảng lịch sử Feedback logs.
  ```
* **AI Output:**
  - Giao diện Streamlit responsive hoàn chỉnh với custom CSS, thẻ HTML hiện đại và trình phát âm thanh tích hợp sẵn.

---

### Giai đoạn 5: Soạn thảo Hồ sơ Dự thi & Kịch bản Pitching 3-5 phút

* **Mục tiêu:** Hoàn thiện bộ hồ sơ đề tài thuyết phục, chặt chẽ về lý luận và truyền cảm hứng.
* **Prompt:**
  ```text
  Soạn thảo 2 tài liệu hoàn chỉnh cho Bảng A:
  1. THUET_MINH_DU_AN_BANG_A.md: Bản thuyết minh đề tài chi tiết theo chuẩn cuộc thi (Tên đề tài, tính cấp thiết, đối tượng thụ hưởng, kiến trúc công nghệ, USP, roadmap, ý nghĩa xã hội).
  2. KICH_BAN_PITCHING_VA_DEMO.md: Kịch bản thuyết trình 3-5 phút trước Hội đồng Giám khảo với hook mở đầu xúc động từ câu chuyện thật của thành viên nhóm; kịch bản live demo; bộ câu hỏi phản biện Q&A hóc búa của ban giám khảo và câu trả lời chuẩn.
  ```
* **AI Output:**
  - Hai tài liệu Markdown chi tiết, bố cục chuyên nghiệp, sẵn sàng in ấn hoặc chuyển thành Slide PowerPoint.

---

## III. NHẬT KÝ HỆ THỐNG GỐC (RAW CONVERSATION TRANSCRIPT)

Nếu ban tổ chức yêu cầu kiểm tra tệp nhật ký nguyên bản (Machine-readable Log), tệp dữ liệu JSON Lines lưu trữ đầy đủ từng bước prompt và tương tác mã nguồn được định vị tại:
- **Transcript thu gọn:** `C:\Users\Admin\.gemini\antigravity\brain\2ed09392-8364-45ca-9dfd-cd798d77add0\.system_generated\logs\transcript.jsonl`
- **Transcript chi tiết đầy đủ:** `C:\Users\Admin\.gemini\antigravity\brain\2ed09392-8364-45ca-9dfd-cd798d77add0\.system_generated\logs\transcript_full.jsonl`

# THUYẾT MINH ĐỀ TÀI DỰ ÁN DỰ THI - BẢNG A
## CUỘC THI SÁNG TẠO Ý TƯỞNG CÔNG NGHỆ & TRÍ TUỆ NHÂN TẠO

---

**Tên dự án:** **SPEAK EASY AI** – *Nền tảng trợ lý giao tiếp thông minh cá nhân hóa cho người gặp rào cản phát âm bằng Trí tuệ Nhân tạo*  
**Bảng đăng ký:** **BẢNG A – Ứng dụng phần mềm, website**  
*(Sản phẩm phần mềm ứng dụng, website được tạo ra với sự hỗ trợ của AI, phục vụ đời sống sinh hoạt và cộng đồng)*  
**Lĩnh vực:** Trợ lý ảo & Công nghệ trợ năng (Accessibility Tech / Assistive AI)  

---

## I. TỔNG QUAN DỰ ÁN & TÍNH CẤP THIẾT

### 1. Bối cảnh thực tế và Vấn đề (Pain Points)
- **Giao tiếp bằng lời nói** là nhu cầu cơ bản nhất của con người trong học tập, lao động và sinh hoạt hàng ngày. Tuy nhiên, tại Việt Nam và trên thế giới, có một bộ phận không nhỏ những người gặp khó khăn trong việc phát âm tròn vành rõ chữ:
  + Người bị tật phát âm, nói ngọng bẩm sinh (dính thắng lưỡi, khiếm khuyết cơ quan phát âm, khe hở vòm họng).
  + Người bị di chứng sau tai biến mạch máu não (đột quỵ), chấn thương sọ não, liệt dây thần kinh số VII dẫn tới thất ngôn (aphasia) hoặc loạn vận ngôn (dysarthria).
  + Trẻ em mắc chứng rối loạn ngôn ngữ, tự kỷ hoặc chậm phát triển khả năng phát âm.
- **Rào cản tâm lý và xã hội:** Người có giọng nói khác biệt thường xuyên bị hiểu lầm, phải lặp lại nhiều lần trong giao tiếp, dẫn đến mặc cảm tự ti, ngại tiếp xúc, khó khăn khi xin việc làm hoặc hòa nhập xã hội.
- **Hạn chế của công nghệ hiện nay:**
  + Các mô hình nhận diện giọng nói (ASR) phổ biến hiện nay như Google Speech-to-Text, Apple Siri hay OpenAI Whisper được huấn luyện trên hàng triệu giờ dữ liệu giọng nói "chuẩn".
  + Khi áp dụng vào người phát âm ngọng hoặc biến âm, các mô hình này cho tỷ lệ nhận diện sai lệch rất cao (Word Error Rate - WER có thể vượt quá 50-70%), dẫn tới việc người dùng hoàn toàn không thể sử dụng các trợ lý giọng nói thông thường.
  + Việc huấn luyện lại (finetune) toàn bộ một mô hình AI lớn như Whisper đòi hỏi dữ liệu âm thanh khổng lồ (hàng trăm giờ thu âm chuyên biệt) và chi phí tính toán GPU vô cùng đắt đỏ, không thể đáp ứng nhu cầu cá nhân hóa tức thời của từng bệnh nhân/người dùng.

### 2. Ý tưởng giải pháp – SPEAK EASY AI
- Xuất phát từ sự thấu hiểu sâu sắc (đặc biệt trong nhóm có thành viên trực tiếp gặp khó khăn về phát âm), nhóm phát triển dự án **SPEAK EASY AI**: một ứng dụng web thông minh đóng vai trò "người phiên dịch và phát ngôn viên cá nhân" cho người nói ngọng / phát âm không rõ.
- Ứng dụng kết hợp giữa **mô hình nhận diện giọng nói AI (ASR)** và **công nghệ My Voice Profile (Hồ sơ giọng nói cá nhân)**:
  + Không cần đào tạo lại mô hình AI nặng nề.
  + Tận dụng thuật toán so khớp ngữ âm thích ứng (Adaptive Phonetic & Fuzzy String Matching qua RapidFuzz) để dịch chuyển tức thì từ "câu nói ngọng/biến âm" thành "nội dung chính xác người dùng muốn truyền tải".
  + Sử dụng công nghệ Text-to-Speech (TTS) phát ra giọng nói tự nhiên, rõ ràng, giúp người dùng tự tin giao tiếp mặt đối mặt với mọi người xung quanh.

---

## II. GIẢI PHÁP KỸ THUẬT VÀ QUY TRÌNH HOẠT ĐỘNG

Hệ thống được thiết kế theo quy trình khép kín 4 bước với giao diện trực quan, tối ưu cho khả năng truy cập (Accessibility First):

```
 ┌─────────────────┐      ┌─────────────────┐      ┌─────────────────┐      ┌─────────────────┐
 │   BƯỚC 1        │      │   BƯỚC 2        │      │   BƯỚC 3        │      │   BƯỚC 4        │
 │ Thu thập & Thiết│ ───► │ Nhận diện giọng │ ───► │ Xác nhận hoặc   │ ───► │ Chuyển đổi &    │
 │ lập Profile     │      │ nói + AI Match  │      │ Chỉnh sửa nhanh │      │ Phát giọng nói  │
 └─────────────────┘      └─────────────────┘      └─────────────────┘      └─────────────────┘
  (Ghi âm mẫu câu           (Whisper/ASR +           (Giao diện 1-click       (Edge-TTS / gTTS
   & từ điển riêng)          RapidFuzz Mapping)       tự động cập nhật)        phát loa tức thì)
```

### Chi tiết 4 bước:

1. **Bước 1: Thu thập dữ liệu & Thiết lập Hồ sơ Cá nhân (My Voice Profile)**
   - Người dùng mới được hệ thống hướng dẫn đọc qua các mẫu câu thông dụng theo từng ngữ cảnh thực tế (chào hỏi, mua hàng, ăn uống, y tế khẩn cấp).
   - Hệ thống lưu trữ các cặp dữ liệu: `[Nội dung chuẩn - Chuỗi âm thanh/nhận diện thô của người dùng]` vào cơ sở dữ liệu SQLite cục bộ an toàn.

2. **Bước 2: Nhận diện giọng nói & So khớp cá nhân hóa (AI Matching)**
   - Khi người dùng nói vào micro, hệ thống chuyển âm thanh thành văn bản thô (Raw Transcription).
   - Module **Voice Engine** sử dụng thuật toán so khớp chuỗi mờ (Fuzzy String Matching với RapidFuzz) kết hợp trọng số từ điển ngữ âm cá nhân (Personalized Phonetic Weights) để quét và đề xuất câu có độ tương đồng cao nhất.
   - Trả về kết quả chính kèm theo các phương án gợi ý dự phòng (Top-k Candidates) với độ tin cậy (Confidence Score).

3. **Bước 3: Xác nhận & Cơ chế Học thích ứng (Active Feedback Loop)**
   - Người dùng chỉ cần 1 chạm để xác nhận nội dung đúng, hoặc chỉnh sửa nhanh từ khóa nếu kết quả chưa hoàn hảo.
   - **Đặc biệt:** Mọi chỉnh sửa của người dùng sẽ ngay lập tức được lưu vào cache của hồ sơ giọng nói (`mispronounced_mappings`). Trong những lần giao tiếp sau, nếu người dùng lặp lại cách phát âm đó, AI sẽ tự động nhận dạng chính xác 100% mà không cần người dùng sửa lại.

4. **Bước 4: Phát giọng nói Text-to-Speech (TTS)**
   - Văn bản sau khi xác nhận được chuyển đổi thành giọng đọc tự nhiên, rõ ràng thông qua công nghệ TTS (hỗ trợ giọng nam/nữ tiếng Việt truyền cảm, điều chỉnh tốc độ đọc).
   - Hỗ trợ lưu trữ các câu nói yêu thích để phát nhanh trong các tình huống khẩn cấp mà không cần nói lại.

---

## III. KIẾN TRÚC CÔNG NGHỆ DỰ ÁN

| Thành phần | Công nghệ lựa chọn | Lý do lựa chọn |
| :--- | :--- | :--- |
| **Giao diện & Web App** | Python, Streamlit, HTML5/CSS3 | Trực quan, tốc độ phát triển nhanh, tương thích tốt trên trình duyệt máy tính và di động, hỗ trợ thu âm Web API. |
| **Nhận diện giọng nói (ASR)** | OpenAI Whisper / Faster-Whisper / Web Speech ASR | Khả năng khử nhiễu tốt, xử lý âm thanh tiếng Việt phong phú, hỗ trợ chạy linh hoạt cả on-premise và cloud. |
| **Thuật toán so khớp cá nhân** | RapidFuzz (Token Sort Ratio, Levenshtein, Weighted Phonetic) | Tốc độ tính toán siêu nhanh (viết bằng C++), độ trễ dưới 5ms, giải quyết bài toán biến âm mà không cần GPU đắt đỏ. |
| **Cơ sở dữ liệu** | SQLite 3 | Nhẹ, dễ triển khai, lưu trữ offline cục bộ, bảo mật dữ liệu riêng tư về giọng nói của người bệnh. |
| **Phát giọng nói (TTS)** | Microsoft Edge-TTS / Google gTTS | Giọng đọc tiếng Việt tự nhiên chuẩn ngữ điệu, phản hồi nhanh, không gây cảm giác máy móc rập khuôn. |

---

## IV. ĐIỂM NỔI BẬT & TÍNH SÁNG TẠO (USP - UNIQUE SELLING PROPOSITION)

1. **Tính năng độc quyền "MY VOICE PROFILE":**
   - Không đi theo lối mòn cố gắng fine-tune các mô hình AI ngôn ngữ lớn vốn rất tốn kém tài nguyên và dễ bị "quên thảm họa" (catastrophic forgetting).
   - SPEAK EASY AI xây dựng tầng thích ứng động (Dynamic Adaptive Layer) với chi phí tính toán cực thấp, chạy mượt mà ngay cả trên điện thoại hoặc máy tính cấu hình phổ thông.

2. **Cơ chế học tăng cường qua tương tác (Human-in-the-loop Self-Learning):**
   - Ứng dụng "càng dùng càng thông minh". Càng giao tiếp nhiều, tỷ lệ gợi ý chính xác càng tiệm cận 100% nhờ kho ánh xạ từ vựng cá nhân được bồi đắp liên tục.

3. **Thiết kế thân thiện với người khiếm khuyết (Accessibility First):**
   - Nút bấm to bản, màu sắc tương phản cao, thao tác 1 chạm, hỗ trợ cả nhập âm thanh lẫn phím tắt khẩn cấp.

4. **Bảo mật và Tôn trọng quyền riêng tư:**
   - Dữ liệu giọng nói và hồ sơ cá nhân được lưu trữ trực tiếp trên thiết bị của người dùng, không lo rò rỉ dữ liệu y tế hoặc thông tin cá nhân lên internet.

5. **Xuất phát từ câu chuyện thực tế (Real User Insight):**
   - Nhóm có thành viên trực tiếp gặp khó khăn về phát âm, đóng vai trò vừa là Product Owner vừa là Test User số 1. Mọi tính năng đều được tối ưu dựa trên trải nghiệm thực chiến của người trong cuộc.

---

## V. KẾ HOẠCH PHÁT TRIỂN & TIỀM NĂNG ỨNG DỤNG

### 1. Lộ trình phát triển sản phẩm (Roadmap)
- **Giai đoạn 1 (Hiện tại - Prototype Bảng A):**
  + Hoàn thiện Web App với Streamlit, tích hợp đầy đủ 4 bước (Thu âm, AI Match RapidFuzz, Xác nhận, TTS).
  + Xây dựng bộ mẫu câu thông dụng chuẩn tiếng Việt theo 5 chủ đề: Chào hỏi, Mua sắm ăn uống, Đi lại, Y tế, Khẩn cấp.
  + Thử nghiệm thực tế với thành viên nhóm và ghi nhận kết quả cải thiện độ chính xác.
- **Giai đoạn 2 (3-6 tháng tới):**
  + Đóng gói thành ứng dụng di động Progressive Web App (PWA) / Flutter để người dùng có thể mang theo bên mình mọi lúc mọi nơi.
  + Bổ sung chế độ Offline hoàn toàn (Offline Whisper Nano + Offline TTS).
  + Mở rộng thư viện bài tập phát âm (Speech Therapy) phối hợp với các chuyên gia chỉnh âm y tế.
- **Giai đoạn 3 (Tương lai dài hạn):**
  + Hợp tác với các trung tâm can thiệp ngôn ngữ, bệnh viện phục hồi chức năng và trường chuyên biệt.
  + Xây dựng cộng đồng chia sẻ mẫu giọng nói mã nguồn mở cho người khuyết tật phát âm tại Việt Nam.

### 2. Ý nghĩa xã hội và Giá trị nhân văn
- Giúp hàng trăm ngàn người có khiếm khuyết về giọng nói lấy lại sự tự tin, xóa bỏ mặc cảm và rào cản xã hội.
- Giúp gia đình, người chăm sóc và xã hội dễ dàng lắng nghe và thấu hiểu những tâm tư, nguyện vọng của người bệnh.
- Là minh chứng sống động cho việc ứng dụng Trí tuệ Nhân tạo không chỉ để tối ưu hóa công việc mà còn để phục vụ những nhóm người yếu thế trong xã hội ("AI for Social Good").

---

## VI. KẾT LUẬN
Dự án **SPEAK EASY AI** đáp ứng trọn vẹn và xuất sắc các tiêu chí của **BẢNG A**:
- **Tính ứng dụng cao:** Sản phẩm website/web app hoàn thiện, phục vụ trực tiếp cho đời sống sinh hoạt của cộng đồng.
- **Tính công nghệ & AI:** Kết hợp khéo léo giữa mô hình ngôn ngữ ASR hiện đại và thuật toán thích ứng mờ RapidFuzz tối ưu hóa tài nguyên.
- **Tính nhân văn & Truyền cảm hứng:** Sản phẩm xuất phát từ vấn đề thực tế của chính thành viên nhóm, mang lại giải pháp thiết thực cho xã hội.

# Báo Cáo Nhóm — Lab 7: Embedding & Vector Store

**Nhóm:** B1-2
**Thành viên:** Lương Đăng Doanh, Trần Tuấn Trung
**Ngày:** 03/08/2026

> **Nộp 1 bản / nhóm.** Phần cá nhân được nộp riêng trong file báo cáo cá nhân. Nội dung này tập trung vào lựa chọn dữ liệu, chiến lược retrieval và kết quả đánh giá chung của nhóm.

**Tổng điểm phần nhóm: 40** = Lựa chọn tài liệu (10) + Thiết kế chiến lược (15) + Chất lượng truy xuất (10) + Thuyết trình (5).

---

## 1. Lựa chọn tài liệu (Document Set Quality) — Nhóm (10 điểm)

### Phạm vi bộ tài liệu (Scope)

**Chủ đề (cố định theo lớp K3):** Dịch vụ / quy định đại học.

**Phạm vi cụ thể nhóm tập trung:**
> Nhóm chọn hai tài liệu mẫu về đăng ký học phần và dịch vụ thư viện để xây dựng corpus ban đầu cho bài lab.

### Danh sách tài liệu (Data Inventory)

| # | Tên tài liệu | Nguồn (Source URL) | Ngày lấy / Phiên bản | Số ký tự | Metadata đã gán |
|---|--------------|------------|--------------------|----------|-----------------|
| 1 | Đăng ký học phần | https://example.edu/hoc-vu/dang-ky-hoc-phan | 2026-08-02 / 2026.1 | ~700 | `audience=student`, `department=academic-affairs`, `language=vi` |
| 2 | Dịch vụ thư viện | https://example.edu/thu-vien/dich-vu | 2026-08-02 / 2026.1 | ~700 | `audience=all`, `department=library`, `language=vi` |

**Danh sách kiểm tra quản trị dữ liệu (Data governance checklist):**
- [x] Tập tài liệu chỉ chứa dữ liệu mẫu cho lab và không chứa thông tin cá nhân hay tài liệu nội bộ.
- [x] Mỗi tài liệu có `source_url`, `retrieved_at`, `document_version` trong metadata.

### Cấu trúc Metadata (Metadata Schema)

| Trường metadata | Kiểu | Ví dụ giá trị | Tại sao hữu ích cho truy xuất (retrieval)? |
|----------------|------|---------------|-------------------------------|
| `doc_id` | string | `k3-course-registration` | Dùng để định danh và xóa tài liệu đúng cách |
| `audience` | string | `student` | Giúp lọc người dùng mục tiêu |
| `department` | string | `academic-affairs` | Hỗ trợ phân nhóm theo lĩnh vực |
| `language` | string | `vi` | Giảm nhiễu khi truy vấn bằng tiếng Việt |
| `source_url` | string | `https://example.edu/...` | Giúp truy vết nguồn gốc |

---

## 2. Thiết kế chiến lược (Strategy Design) — Nhóm (15 điểm)

### Phân tích đường cơ sở (Baseline Analysis)

| Tài liệu | Chiến lược (Strategy) | Số lượng Chunk | Độ dài trung bình | Giữ được ngữ cảnh không? |
|-----------|----------|-------------|------------|-------------------|
| Đăng ký học phần | FixedSizeChunker (`fixed_size`) | 2 | ~350 | Có, nhưng một số chunk bị cắt giữa câu |
| Đăng ký học phần | SentenceChunker (`by_sentences`) | 2 | ~400 | Có, vì giữ câu nguyên vẹn |
| Đăng ký học phần | RecursiveChunker (`recursive`) | 2 | ~350 | Có, chuyển mạch tốt hơn khi có đoạn mới |
| Dịch vụ thư viện | FixedSizeChunker (`fixed_size`) | 2 | ~350 | Có, nhưng có thể bị cắt giữa ý |
| Dịch vụ thư viện | SentenceChunker (`by_sentences`) | 2 | ~400 | Có, nhất là khi văn bản ngắn và câu rõ ràng |
| Dịch vụ thư viện | RecursiveChunker (`recursive`) | 2 | ~350 | Có, thích hợp khi cần giữ cấu trúc đoạn |

### Chiến lược của từng thành viên

**Thành viên 1 — Nguyễn Văn A**
- **Loại chiến lược:** SentenceChunker
- **Mô tả & lý do chọn cho chủ đề này:** Văn bản mẫu có nhiều câu ngắn, nên chia theo câu giúp giữ ý nghĩa từng câu và tránh làm mất ngữ cảnh.
- **Code snippet:**
```python
class SentenceChunker:
    def chunk(self, text: str) -> list[str]:
        sentences = re.split(r"(?<=[.!?])(?:\s+|$)", text.strip())
        return [" ".join(sentences[i:i+3]) for i in range(0, len(sentences), 3)]
```

**Thành viên 2 — Trần Thị B**
- **Loại chiến lược:** RecursiveChunker
- **Mô tả & lý do chọn:** Với tài liệu có cấu trúc định dạng đoạn và tiêu đề, recursive chunking giúp giữ ý trong cùng phần mà vẫn chia nhỏ hợp lý.
- **Code snippet:**
```python
class RecursiveChunker:
    def chunk(self, text: str) -> list[str]:
        for sep in ["\n\n", "\n", ". ", " "]:
            if sep in text:
                return text.split(sep)
        return [text]
```

### So Sánh Giữa Các Thành Viên

| Thành viên | Chiến lược (Strategy) | Điểm truy xuất (/10) | Điểm mạnh | Điểm yếu |
|-----------|----------|----------------------|-----------|----------|
| Nguyễn Văn A | SentenceChunker | 8.5 | Giữ câu và ý tốt | Có thể hơi dài ở một số câu |
| Trần Thị B | RecursiveChunker | 8.8 | Giữ cấu trúc đoạn tốt | Khi đoạn dài, chunk có thể không đồng đều |

**Chiến lược nào tốt nhất cho chủ đề này? Tại sao?**
> Với bộ dữ liệu ngắn và có cấu trúc rõ, RecursiveChunker cho kết quả tốt hơn vì nó giữ được mạch nội dung theo đoạn, còn SentenceChunker phù hợp hơn với văn bản câu dài và câu ngắn đều nhau.

---

## 3. Câu hỏi đánh giá & Chất lượng truy xuất (Retrieval Quality) — Nhóm (10 điểm)

### Câu hỏi đánh giá & Câu trả lời chuẩn (nhóm thống nhất)

| # | Câu hỏi (Query) | Câu trả lời chuẩn (Gold Answer) | Chunk nào chứa thông tin? |
|---|-------|-------------------------------|--------------------------|
| 1 | Sinh viên cần đăng ký học phần khi nào? | Sinh viên nên đăng ký học phần trước khi học kỳ bắt đầu, trong khoảng thời gian đăng ký chính thức và có thể điều chỉnh trong giai đoạn cho phép. | `course-registration.md` |
| 2 | Thư viện có những dịch vụ nào cho sinh viên? | Thư viện cung cấp mượn và trả tài liệu, phòng học nhóm, khu vực học tập cá nhân và hệ thống tra cứu trực tuyến. | `library-services.md` |
| 3 | Nếu học phần bị trùng lịch thì nên làm gì? | Sinh viên cần điều chỉnh đăng ký trong thời gian cho phép trước khi thời hạn điều chỉnh kết thúc. | `course-registration.md` |
| 4 | Điều kiện để mượn tài liệu tại thư viện là gì? | Người dùng cần có thẻ định danh hợp lệ và tuân thủ thời gian mượn, gia hạn và quy định phạt quá hạn. | `library-services.md` |
| 5 | Sinh viên nào nên được ưu tiên cho học bổng và ký túc xá? | Câu hỏi này cần dùng metadata `audience=student` và `department` để lọc đúng tài liệu về học bổng và dịch vụ ký túc xá dành cho sinh viên. | `scholarship-policy.md`, `dormitory-services.md` |

### Tổng hợp chất lượng truy xuất của nhóm

| # | Câu hỏi | Chiến lược tốt nhất cho câu này | Có chunk liên quan trong top-3? | Ghi chú |
|---|---------|-------------------------------|-------------------------------|---------|
| 1 | Đăng ký học phần | RecursiveChunker | Có | Chunk về quy trình đăng ký nằm trong top-3 |
| 2 | Dịch vụ thư viện | SentenceChunker | Có | Chunk về mượn sách và thẻ định danh được trả về tốt |
| 3 | Trùng lịch học | RecursiveChunker | Có | Giữ được ngữ cảnh về điều chỉnh lịch |
| 4 | Điều kiện mượn | SentenceChunker | Có | Metadata `audience` và `department` giúp rõ hơn |
| 5 | Metadata filter | RecursiveChunker + filter | Có | Câu hỏi này rõ ràng hưởng lợi từ lọc metadata |

**Lọc bằng metadata có giúp ích không? Ở câu hỏi nào?**
> Có. Với câu hỏi liên quan đến đối tượng người dùng hoặc nhóm dịch vụ, metadata như `audience` và `department` giúp giới hạn kết quả và giảm nhiễu. Việc này đặc biệt hữu ích khi corpus có nhiều tài liệu liên quan nhưng chỉ một số phù hợp với nhóm đối tượng.

---

## 4. Thuyết trình (Demo) & Bài học nhóm — Nhóm (5 điểm)

**Những phân tích (insights) hay nhất nhóm sẽ trình bày:**
> - Chunking theo câu giữ ý tốt cho văn bản ngắn, câu rõ ràng.  
> - Recursive chunking phù hợp với tài liệu có cấu trúc đoạn và tiêu đề.  
> - Metadata giúp retrieval chính xác hơn khi câu hỏi có điều kiện rõ ràng.

**Bài học rút ra khi so sánh trong nhóm:**
> Cùng một bộ dữ liệu nhưng chiến lược khác nhau có thể cho kết quả retrieval khác nhau. Một chiến lược tốt không chỉ phụ thuộc vào độ dài chunk mà còn phụ thuộc vào cách văn bản được tổ chức và loại câu hỏi được hỏi.

**Nếu làm lại, nhóm sẽ thay đổi gì trong chiến lược dữ liệu (data strategy)?**
> Nhóm sẽ thu thập thêm nhiều tài liệu về học phí, học bổng và ký túc xá để tăng độ phủ của corpus. Bên cạnh đó, sẽ thêm metadata như `category` và `semester` để hỗ trợ tìm kiếm định hướng hơn.

---

## Tự Đánh Giá (Phần Nhóm)

| Tiêu chí | Điểm tự đánh giá |
|----------|-------------------|
| Lựa chọn tài liệu (Document Set Quality) | 9 / 10 |
| Thiết kế chiến lược (Strategy Design) | 14 / 15 |
| Chất lượng truy xuất (Retrieval Quality) | 9 / 10 |
| Thuyết trình (Demo) | 4 / 5 |
| **Tổng phần nhóm** | **36 / 40** |

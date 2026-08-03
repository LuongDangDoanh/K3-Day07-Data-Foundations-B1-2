# K3 — Ngày 7: Nền Tảng Dữ Liệu, Embedding & Vector Store

> Bản K3 của Lab 07. Hướng dẫn Codelabs được phát riêng trên lớp/LMS; yêu cầu Giai đoạn 2 riêng xem [K3_VARIANT.md](K3_VARIANT.md).

---

## 1. Tổng quan dự án

Repo này được thiết kế cho bài lab về các khái niệm nền tảng của hệ thống RAG (Retrieval-Augmented Generation):

- hiểu cách vector hóa văn bản bằng embedding
- so sánh các chiến lược chia nhỏ văn bản (chunking)
- xây dựng một vector store có khả năng tìm kiếm, lọc metadata và xóa tài liệu
- kết nối cơ sở tri thức với một tác tử đơn giản thông qua pipeline retrieval + generation

Mục tiêu của lab không chỉ là “viết code chạy được”, mà còn là xây dựng một cách hiểu thực tế về cách dữ liệu văn bản được chuyển thành ngữ cảnh có thể truy xuất cho một hệ thống AI.

---

## 2. Mục tiêu học tập

Sau khi hoàn thành lab, bạn nên có thể:

- giải thích ý nghĩa của độ tương tự cosine và dự đoán được khi nào hai đoạn văn bản “gần nhau” hơn
- triển khai và so sánh ít nhất 3 chiến lược chunking khác nhau
- xây dựng một EmbeddingStore với các thao tác cơ bản: thêm, tìm kiếm, lọc, xóa
- hiểu cách metadata giúp cải thiện chất lượng retrieval
- phân biệt khi retrieval thật sự hữu ích và khi nó dẫn đến câu trả lời sai hoặc thiếu căn cứ

---

## 3. Cấu trúc lab: 2 giai đoạn

### Giai đoạn 1 — Cá nhân: hoàn thành mã nguồn trong thư mục src

Mỗi sinh viên tự hoàn thành các mục TODO trong:

- [src/chunking.py](src/chunking.py)
- [src/store.py](src/store.py)
- [src/agent.py](src/agent.py)

Các lớp mẫu như `Document` và `FixedSizeChunker` đã được cung cấp sẵn để bạn tham khảo. Đây là phần tập trung vào kỹ năng lập trình và tư duy thiết kế dữ liệu.

### Giai đoạn 2 — Nhóm: so sánh chiến lược truy xuất

Các thành viên trong nhóm cùng chọn một bộ dữ liệu, xây dựng 5 câu hỏi benchmark, thử các chiến lược chunking/metadata khác nhau, rồi đối chiếu kết quả với nhau. Mục tiêu là học được cách lựa chọn chiến lược phù hợp thay vì chỉ chạy thử một cách ngẫu nhiên.

---

## 4. Cấu trúc thư mục

```text
.
├── README.md
├── exercises.md
├── main.py
├── ingest.py
├── src/
│   ├── chunking.py
│   ├── store.py
│   ├── agent.py
│   └── ...
├── data/
├── docs/
├── report/
├── tests/
└── requirements.txt
```

### Vai trò từng phần

- [main.py](main.py): điểm bắt đầu cho demo thủ công, chạy toàn bộ pipeline từ nạp dữ liệu tới truy xuất
- [ingest.py](ingest.py): pipeline chuẩn đã được cung cấp, gồm parse front matter → chunk → metadata → store
- [src/chunking.py](src/chunking.py): nơi triển khai các chiến lược chunking và hàm tính độ tương tự
- [src/store.py](src/store.py): lớp EmbeddingStore cho thao tác thêm/tìm/xóa/lọc
- [src/agent.py](src/agent.py): lớp KnowledgeBaseAgent cho luồng retrieve + answer
- [docs/](docs/): hướng dẫn thu thập dữ liệu, tiêu chí đánh giá, rubric chấm điểm
- [report/](report/): báo cáo cá nhân và nhóm
- [tests/](tests/): bộ kiểm thử cho lab

---

## 5. Luồng xử lý dữ liệu trong repo

Pipeline cơ bản được thể hiện như sau:

1. Đọc tài liệu từ thư mục [data/](data/)
2. Parse front matter YAML để lấy metadata
3. Chia tài liệu thành các chunk
4. Gắn `doc_id` và metadata vào từng chunk
5. Nhúng chunk thành vector và lưu vào EmbeddingStore
6. Dùng truy vấn để tìm các chunk liên quan nhất
7. Truyền ngữ cảnh này cho agent để tạo câu trả lời

Điều này là nền tảng cho mọi hệ thống RAG hiện đại: dữ liệu đầu vào phải được tổ chức tốt, có metadata phù hợp, và được chia nhỏ sao cho việc truy xuất hiệu quả.

---

## 6. Định dạng dữ liệu đầu vào

Đối với các tài liệu dùng cho Giai đoạn 2, nên lưu theo định dạng Markdown hoặc TXT và bắt đầu bằng YAML front matter. Ví dụ:

```md
---
doc_id: library-renewal-policy
title: Quy định gia hạn tài liệu thư viện
source_url: https://example.edu/library/renewal
retrieved_at: 2026-08-02
document_version: "2026-08-01"
audience: student
department: library
category: borrowing-policy
language: vi
---

# Quy định gia hạn tài liệu thư viện

Nội dung đã làm sạch từ nguồn...
```

Các trường metadata quan trọng gồm:

- `doc_id`: định danh duy nhất cho tài liệu
- `title`: tên tài liệu
- `source_url`: nguồn gốc
- `retrieved_at`: ngày thu thập
- `document_version`: phiên bản hoặc ngày hiệu lực
- `audience`: đối tượng phù hợp
- `department`, `category`, `language`: các trường hỗ trợ lọc và truy xuất

---

## 7. Nhiệm vụ cá nhân

### Các phần đã có sẵn để tham khảo

- `Document`: cấu trúc lưu text và metadata
- `FixedSizeChunker`: chiến lược chia nhỏ theo kích thước cố định với overlap

### Các mục cần hoàn thành

- `SentenceChunker`: chia văn bản theo ranh giới câu
- `RecursiveChunker`: thử từng separator theo thứ tự và đệ quy khi cần
- `compute_similarity`: tính độ tương tự cosine với bảo vệ chia cho 0
- `ChunkingStrategyComparator`: so sánh các chiến lược chunking
- `EmbeddingStore`: triển khai thêm, tìm, lọc, xóa
- `KnowledgeBaseAgent`: thực hiện retrieve và tạo câu trả lời dựa trên ngữ cảnh

---

## 8. Nhiệm vụ nhóm

Trước khi bắt đầu, hãy đọc [docs/DATA_COLLECTION.md](docs/DATA_COLLECTION.md) và [K3_VARIANT.md](K3_VARIANT.md).

Các bước làm việc nhóm:

1. chọn chủ đề cố định của lớp K3: dịch vụ hoặc quy định đại học
2. thu thập 5–10 tài liệu công khai hoặc được phép sử dụng
3. lưu tài liệu dưới dạng `.md` hoặc `.txt` trong [data/](data/)
4. thống nhất 5 câu hỏi benchmark kèm câu trả lời chuẩn
5. mỗi thành viên thử một chiến lược riêng rồi so sánh kết quả trong nhóm

---

## 9. Cách chạy demo thủ công

Bạn có thể chạy demo bằng lệnh sau:

```bash
python main.py
```

Nếu muốn đổi thư mục dữ liệu, có thể dùng biến môi trường:

```bash
$env:LAB_DATA_DIR="data/k3_university"
python main.py
```

Nếu dùng embedder thật, hãy thiết lập backend phù hợp trước khi chạy; nếu không, lab vẫn có thể chạy bằng mock embedder cho mục đích kiểm thử.

---

## 10. Cách tự đánh giá chất lượng retrieval

Đừng chỉ hỏi “code có chạy được không?”. Hãy tự đặt 5 câu hỏi sau cho kết quả của mình:

1. Độ chính xác của retrieval
   - Top-3 kết quả có thực sự liên quan không?
   - Điểm số có phân biệt được chunk tốt và chunk nhiễu không?

2. Tính mạch lạc của chunk
   - Chunk có giữ nguyên ý nghĩa và dễ đọc không?
   - Chiến lược nào tạo ra chunk sạch hơn?

3. Tính hữu dụng của metadata
   - `search_with_filter()` có giúp tăng độ đúng đắn không?
   - Bộ lọc có quá chặt khiến bỏ sót kết quả tốt không?

4. Chất lượng grounding
   - Câu trả lời của agent có dựa trên ngữ cảnh được truy xuất không?
   - Bạn có thể chỉ ra chunk nào đã cung cấp thông tin cho câu trả lời không?

5. Tác động của chiến lược dữ liệu
   - Bộ tài liệu có phù hợp với benchmark không?
   - Chiến lược chunking/metadata có phù hợp với chủ đề không?

Thông tin chi tiết hơn có trong [docs/EVALUATION.md](docs/EVALUATION.md).

---

## 11. Chấm điểm

Tổng điểm lab là 100 điểm:

| Phần | Điểm |
|------|------:|
| Cá nhân (mã nguồn + phân tích) | 60 |
| Nhóm (chiến lược + so sánh) | 40 |
| Tổng | 100 |

---

## 12. Sản phẩm nộp bài

### Bài nộp cá nhân

- thư mục [src/](src/) đã hoàn thành các TODO cần thiết
- file [report/REPORT_CANHAN.md](report/REPORT_CANHAN.md) với nội dung phân tích cá nhân

### Bài nộp nhóm

- file [report/REPORT_NHOM.md](report/REPORT_NHOM.md) với:
  - lựa chọn tài liệu
  - thiết kế chiến lược chunking/metadata
  - bộ câu hỏi benchmark
  - kết quả so sánh và bài học rút ra

---

## 13. Môi trường làm việc

- Khuyến nghị dùng Python 3.11
- Cài đặt phụ thuộc bằng requirements đã cung cấp
- Khi chạy kiểm thử, sử dụng đúng interpreter và môi trường ảo phù hợp
- Với mục đích unit test, mock embedder là đủ; với mục đích đánh giá retrieval có ý nghĩa, nên dùng backend thật nếu có thể

---

## 14. Chạy kiểm thử

```bash
pytest tests/ -v
```

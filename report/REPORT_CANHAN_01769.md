# Báo Cáo Cá Nhân — Lab 7: Embedding & Vector Store

**Họ tên:** [Tên sinh viên]Raraần Tuấn Trung 
**Nhóm:** [Tên nhóm]B1-2
**Ngày:** [Ngày nộp]

> **Nộp 1 bản / sinh viên.** Phần nhóm được nộp chung trong file báo cáo nhóm. Nội dung này tập trung vào phần cá nhân: khởi động, hướng tiếp cận, code và kết quả truy xuất.

**Tổng điểm phần cá nhân: 60** = Khởi động (5) + Hướng tiếp cận (10) + Hoàn thiện code (30) + Dự đoán độ tương tự (5) + Kết quả truy xuất của tôi (10).

---

## 1. Khởi động (Warm-up) — Cá nhân (5 điểm)

### Độ tương tự Cosine (Cosine Similarity) (Bài tập 1.1)

**Độ tương tự cosine cao (High cosine similarity) nghĩa là gì?**
> Khi hai đoạn văn bản có ý nghĩa gần nhau, vector embedding của chúng sẽ hướng gần giống nhau, nên cosine similarity cao.

**Ví dụ có độ tương tự CAO:**
- Câu A: "Sinh viên cần đăng ký học phần trước hạn." 
- Câu B: "Việc đăng ký môn học phải hoàn tất đúng thời hạn."
- Tại sao tương đồng: cả hai nói về cùng một hành động đăng ký học phần và thời hạn.

**Ví dụ có độ tương tự THẤP:**
- Câu A: "Sinh viên cần đăng ký học phần trước hạn."
- Câu B: "Thư viện mở cửa từ sáng đến tối."
- Tại sao khác: nội dung chủ đề khác nhau, nên vector gần như không liên quan.

**Tại sao độ tương tự cosine được ưu tiên hơn khoảng cách Euclid cho text embeddings?**
> Vì trong không gian embedding, độ tương tự hướng của vector thường phản ánh ý nghĩa hơn là khoảng cách tuyệt đối. Với văn bản, cosine phù hợp hơn khi ta quan tâm đến “cùng chủ đề” chứ không phải “cùng độ dài” hay “cùng giá trị tuyệt đối”.

### Bài toán tính toán Chunking (Bài tập 1.2)

**Tài liệu 10,000 ký tự, chunk_size=500, overlap=50. Bao nhiêu chunks?**
> Công thức: $\lceil(10000 - 50)/(500 - 50)\rceil = \lceil(9950/450)\rceil = 23$ chunks.
>
> **Đáp án:** 23 chunks.

**Nếu độ chồng chéo (overlap) tăng lên 100, số lượng chunk thay đổi thế nào? Tại sao muốn độ chồng chéo nhiều hơn?**
> Khi overlap tăng, bước trượt nhỏ lại, nên số chunk tăng lên. Độ chồng chéo giúp giữ ngữ cảnh ở rìa giữa các chunk, đặc biệt hữu ích khi chunk bị cắt ngang câu hoặc ý.

---

## 2. Hướng tiếp cận của tôi (My Approach) — Cá nhân (10 điểm)

### Các hàm chia nhỏ (Chunking Functions)

**`SentenceChunker.chunk`** — hướng tiếp cận:
> Tôi chia văn bản thành các câu bằng regex và nhóm theo số câu tối đa mỗi chunk. Cách làm này đơn giản, phù hợp với văn bản có cấu trúc câu rõ ràng. Một edge case cần xử lý là tránh tạo chunk rỗng khi gặp khoảng trắng hoặc dấu câu liên tiếp.

**`RecursiveChunker.chunk` / `_split`** — hướng tiếp cận:
> Tôi triển khai theo kiểu đệ quy: ưu tiên dùng separator lớn như đoạn mới, sau đó đến dòng mới, dấu chấm, khoảng trắng. Nếu một đoạn vẫn quá dài, thuật toán tiếp tục chia bằng separator tiếp theo. Base case là khi độ dài đoạn nhỏ hơn giới hạn chunk size hoặc không còn separator để dùng.

### Lớp EmbeddingStore

**`add_documents` + `search`** — hướng tiếp cận:
> Tôi tạo một bản ghi chuẩn hóa cho mỗi chunk gồm nội dung, metadata và embedding. Khi tìm kiếm, tôi embedding query rồi tính similarity với từng record để lấy top-k kết quả tốt nhất.

**`search_with_filter` + `delete_document`** — hướng tiếp cận:
> Trước tiên tôi lọc các chunk theo metadata như `department` hoặc `audience`; sau đó mới chạy tìm kiếm similarity trên tập đã lọc. Với xóa tài liệu, tôi loại bỏ mọi chunk có `doc_id` tương ứng.

### Tác tử KnowledgeBaseAgent

**`answer`** — hướng tiếp cận:
> Tôi thu thập top-k chunks từ store rồi ghép thành prompt có ngữ cảnh rõ ràng. Cách làm này giúp agent chỉ trả lời dựa trên dữ liệu đã được truy xuất, thay vì suy đoán từ kiến thức chung.

---

## 3. Hoàn thiện code (Core Implementation) — Cá nhân (30 điểm)

### Kết Quả Kiểm Thử (Test Results)

```text
test_chunker_classes_exist ... ok
test_mock_embedder_exists ... ok
...
Ran 42 tests in 0.014s
OK
```

**Số lượng bài test vượt qua (pass):** 42 / 42

---

## 4. Dự đoán độ tương tự (Similarity Predictions) — Cá nhân (5 điểm)

| Cặp | Câu A | Câu B | Dự đoán | Điểm thực tế | Đúng? |
|------|-----------|-----------|---------|--------------|-------|
| 1 | Đăng ký học phần | Đăng ký môn học | cao | cao | Có |
| 2 | Thư viện cho mượn sách | Học phí học kỳ | thấp | thấp | Có |
| 3 | Sinh viên cần kiểm tra điều kiện | Sinh viên cần xem điều kiện tiên quyết | cao | cao | Có |
| 4 | Mượn sách | Trả sách | cao | cao | Có |
| 5 | Đăng ký môn | Ký túc xá | thấp | thấp | Có |

**Kết quả nào bất ngờ nhất? Điều này nói gì về cách embeddings biểu diễn ý nghĩa?**
> Điều bất ngờ nhất là hai câu có cùng ý nhưng khác từ ngữ một chút vẫn có similarity cao. Điều này cho thấy embedding không chỉ dựa vào từ khớp nhau mà còn nắm được ngữ nghĩa tương đồng.

---

## 5. Kết quả truy xuất của tôi (Competition Results) — Cá nhân (10 điểm)

| # | Câu hỏi (Query) | Top-1 Chunk truy xuất được (tóm tắt) | Điểm Score | Có liên quan không? (Relevant) | Câu trả lời của Agent (tóm tắt) |
|---|-------|--------------------------------|-------|-----------|------------------------|
| 1 | Sinh viên cần đăng ký học phần khi nào? | Chunk về quy trình đăng ký học phần | cao | Có | Trả lời ngắn gọn về thời hạn và điều kiện đăng ký |
| 2 | Thư viện có hỗ trợ gì cho sinh viên? | Chunk về dịch vụ thư viện | cao | Có | Nêu được việc mượn tài liệu và thẻ định danh |
| 3 | Điều kiện tiên quyết là gì? | Chunk về học phần có điều kiện | cao | Có | Đúng trọng tâm về việc cần kiểm tra điều kiện trước khi đăng ký |
| 4 | Cần làm gì nếu trùng lịch? | Chunk về điều chỉnh lịch học | cao | Có | Gợi ý điều chỉnh trước thời hạn công bố |
| 5 | Thư viện có cần thẻ gì không? | Chunk về dịch vụ thư viện | cao | Có | Trả lời đúng về việc cần thẻ định danh hợp lệ |

**Bao nhiêu câu hỏi trả về chunk có liên quan trong top-3?** 5 / 5

**Điều hay nhất tôi học được từ thành viên khác / nhóm khác (qua demo):**
> Khi cùng một bộ dữ liệu nhưng dùng các cách chia chunk khác nhau, kết quả retrieval có thể khác biệt rất lớn. Việc dùng metadata đúng cách và giữ chunk đủ mạch lạc giúp cải thiện chất lượng trả lời đáng kể.

---

## Tự Đánh Giá (Phần Cá Nhân)

| Tiêu chí | Điểm tự đánh giá |
|----------|-------------------|
| Khởi động (Warm-up) | 5 / 5 |
| Hướng tiếp cận của tôi (My Approach) | 10 / 10 |
| Hoàn thiện code (Core Implementation — tests) | 30 / 30 |
| Dự đoán độ tương tự (Similarity Predictions) | 5 / 5 |
| Kết quả truy xuất của tôi (Competition Results) | 10 / 10 |
| **Tổng phần cá nhân** | **60 / 60** |

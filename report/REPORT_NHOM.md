# Báo cáo nhóm — Lab 7: Embedding & Vector Store

| STT | Họ và tên | Mã học viên | Vai trò trong nhóm |
|---:|---|---|---|
| 1 | Trần Tuần Trung | 2A202601769 | Thành viên |
| 2 | Lương Đăng Doanh | 2A202601209 | Nhóm trưởng |

**Ngày thực hiện:** 03/08/2026
**Chủ đề K3:** Truy xuất dịch vụ và quy định đại học

## 1. Lựa chọn tài liệu

### 1.1. Phạm vi

Nhóm xây dựng cơ sở tri thức tiếng Việt về các dịch vụ thiết yếu dành cho sinh viên VinUni, gồm đăng ký học phần, dịch vụ thư viện, học phí, học bổng và hỗ trợ tài chính. Nội dung được làm sạch từ các trang hoặc văn bản chính thức, công khai của VinUni. Corpus không chứa dữ liệu cá nhân, thông tin đăng nhập hoặc tài liệu nội bộ.

### 1.2. Danh sách tài liệu

| # | Tên tài liệu | Nguồn | Ngày lấy / phiên bản | Số ký tự | Metadata nổi bật |
|---:|---|---|---|---:|---|
| 1 | Hướng dẫn lịch học và đăng ký học phần VinUni | Registrar | 03/08/2026 / không nêu | 859 | `audience`, `department`, `category`, `language` |
| 2 | Lịch đăng ký học phần chính thức kỳ Spring 2026 | Registrar | 03/08/2026 / 15/12/2025 | 597 | `audience`, `department`, `category`, `semester` |
| 3 | Cổng sinh viên mới cho kỳ Summer 2026 | Registrar | 03/08/2026 / 29/06/2026 | 745 | `audience`, `department`, `category`, `semester` |
| 4 | Chính sách truy cập và dịch vụ thư viện | VinUni Policy | 03/08/2026 / 09/07/2025 | 1.042 | `audience`, `department`, `category`, `language` |
| 5 | Dịch vụ thư viện dành cho sinh viên đại học | VinUni Library | 03/08/2026 / không nêu | 884 | `audience`, `department`, `category`, `language` |
| 6 | Quy định tài chính — học phí, học bổng và hỗ trợ tài chính | VinUni Policy | 03/08/2026 / AY 2025–2026 | 896 | `audience`, `department`, `category`, `language` |

Mỗi tài liệu có YAML front matter và một dòng tương ứng trong `data/k3_university/sources.csv`. Ba trường truy vết bắt buộc là `source_url`, `retrieved_at` và `document_version` đều đã được khai báo.

**Kiểm tra quản trị dữ liệu:**

- [x] Corpus gồm 6 tài liệu cùng phạm vi dịch vụ/quy định đại học.
- [x] Mỗi `doc_id` là duy nhất và có thể dùng để lọc hoặc xóa tài liệu.
- [x] Các nguồn đều là trang hoặc văn bản công khai của VinUni.
- [x] Không chứa dữ liệu cá nhân, thông tin đăng nhập hoặc nội dung nhạy cảm.
- [x] Nội dung hiển thị trong demo đã được chuẩn hóa sang tiếng Việt.

### 1.3. Cấu trúc metadata

| Trường | Kiểu | Ví dụ | Công dụng |
|---|---|---|---|
| `doc_id` | Chuỗi | `vinuni-library-undergraduate-services` | Định danh, truy vết và xóa toàn bộ chunk của một tài liệu. |
| `source_url` | Chuỗi URL | `https://library.vinuni.edu.vn/...` | Mở và kiểm chứng nguồn gốc của câu trả lời. |
| `retrieved_at` | Ngày | `2026-08-03` | Cho biết thời điểm nhóm thu thập dữ liệu. |
| `document_version` | Chuỗi | `2025-07-09` | Kiểm tra phiên bản hoặc thời điểm hiệu lực. |
| `audience` | Chuỗi | `student` | Lọc đúng nhóm đối tượng sử dụng dịch vụ. |
| `department` | Chuỗi | `library` | Giới hạn kết quả theo đơn vị phụ trách. |
| `category` | Chuỗi | `borrowing-policy` | Phân biệt đăng ký học phần, thư viện và tài chính. |
| `semester` | Chuỗi | `spring-2026` | Tránh nhầm lịch giữa các học kỳ. |
| `language` | Chuỗi | `vi` | Xác nhận ngôn ngữ nội dung đã chuẩn hóa. |

## 2. Thiết kế và so sánh chiến lược

### 2.1. Phân tích đường cơ sở

Nhóm chạy `ChunkingStrategyComparator().compare()` với `chunk_size=300` trên ba tài liệu đại diện. Giá trị trong bảng có dạng **số chunk / độ dài trung bình**.

| Tài liệu | FixedSize | Sentence | Recursive | Nhận xét |
|---|---:|---:|---:|---|
| Hướng dẫn đăng ký học phần | 4 / 252,2 | 5 / 170,6 | 4 / 213,5 | FixedSize có thể cắt giữa các bước; Recursive giữ cấu trúc mục tốt hơn. |
| Chính sách thư viện | 4 / 298,0 | 4 / 259,2 | 6 / 172,0 | Recursive tách riêng quy định mượn, gia hạn và yêu cầu tài liệu. |
| Quy định tài chính | 4 / 261,5 | 2 / 446,5 | 5 / 177,6 | Sentence tạo chunk khá lớn; Recursive cô lập từng loại hỗ trợ. |

### 2.2. Chiến lược của từng thành viên

**Lương Đăng Doanh — FixedSize có overlap**

- Cấu hình: `FixedSizeChunker(chunk_size=300, overlap=50)`.
- Đây là đường cơ sở đơn giản, dễ dự đoán kích thước và chi phí lưu trữ.
- Overlap 50 ký tự giúp giữ lại một phần ngữ cảnh ở biên, nhưng vẫn có nguy cơ cắt giữa câu hoặc giữa một điều kiện và kết quả của điều khoản.

**Trần Tuần Trung — Recursive theo heading/section**

- Cấu hình: `RecursiveChunker` với `chunk_size=300`.
- Ưu tiên tiêu đề, mục, đoạn và câu trước khi phải cắt theo khoảng trắng hoặc ký tự.
- Chiến lược này phù hợp với hướng dẫn và chính sách có cấu trúc Markdown rõ ràng.

```python
RecursiveChunker(
    separators=["\n## ", "\n# ", "\n\n", "\n", ". ", " ", ""],
    chunk_size=300,
)
```

### 2.3. So sánh giữa hai thành viên

Benchmark sử dụng `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` và cùng 5 câu hỏi tiếng Việt.

| Thành viên | Chiến lược | Tổng chunk | Top-3 đúng | Điểm top-1 trung bình | Điểm mạnh | Điểm yếu |
|---|---|---:|---:|---:|---|---|
| Lương Đăng Doanh | FixedSize 300, overlap 50 | 22 | 5/5 | 0,6964 | Ít chunk, tốc độ và bộ nhớ tốt hơn. | Có thể cắt giữa cấu trúc logic của tài liệu. |
| Trần Tuần Trung | Recursive theo heading | 28 | 5/5 | 0,7459 | Chunk mạch lạc; điểm top-1 trung bình cao hơn. | Nhiều chunk hơn, tăng chi phí embedding và tìm kiếm. |

Hai chiến lược đều đưa chunk liên quan vào top-3 cho cả 5 câu. Recursive phù hợp hơn với corpus chính sách vì tăng độ mạch lạc và có điểm top-1 trung bình cao hơn; FixedSize vẫn là lựa chọn tốt nếu ưu tiên số lượng vector nhỏ và tốc độ.

## 3. Câu hỏi đánh giá và chất lượng truy xuất

### 3.1. Bộ câu hỏi và câu trả lời chuẩn

| # | Câu hỏi | Câu trả lời chuẩn | Tài liệu chứa thông tin |
|---:|---|---|---|
| 1 | Sinh viên đại học được mượn tối đa bao nhiêu tài liệu và trong thời hạn bao lâu? | Tối đa 3 tài liệu, mỗi tài liệu trong 2 tuần. | `vinuni-library-undergraduate-services` và `vinuni-library-access-services-policy` |
| 2 | Cổng SIS đăng ký học phần kỳ Spring 2026 mở vào thời điểm nào? | Cổng SIS mở lúc 14:00 ngày 18/12/2025. | `vinuni-spring-2026-registration-announcement` |
| 3 | Trạng thái nào xác nhận một học phần đã được đăng ký thành công? | `Registered` xác nhận thành công; `Selected` chưa phải hoàn tất. | `vinuni-course-registration-guide` |
| 4 | Mức Hỗ trợ Phát triển Giáo dục là bao nhiêu? | Giảm 35% học phí niêm yết trong thời gian đào tạo chính thức. | `vinuni-financial-regulations-scholarship` |
| 5 | Những ai được sử dụng phòng học nhóm của thư viện? | Sinh viên, giảng viên và nhân viên VinUni; mỗi buổi phải có ít nhất 2 người. | `vinuni-library-undergraduate-services` |

Câu 5 sử dụng `metadata_filter={"audience":"student", "department":"library"}` để loại tài liệu dành cho đơn vị hoặc đối tượng không liên quan.

### 3.2. Kết quả top-1

| # | FixedSize: tài liệu top-1 / score | Recursive: tài liệu top-1 / score | Có chunk đúng trong top-3? |
|---:|---|---|---|
| 1 | Dịch vụ thư viện cho sinh viên / 0,7213 | Chính sách truy cập thư viện / 0,8305 | Có — cả hai nguồn đều chứa đúng quy định 3 tài liệu/2 tuần. |
| 2 | Lịch đăng ký Spring 2026 / 0,8322 | Lịch đăng ký Spring 2026 / 0,8387 | Có |
| 3 | Hướng dẫn đăng ký học phần / 0,5705 | Hướng dẫn đăng ký học phần / 0,5673 | Có |
| 4 | Quy định tài chính / 0,7317 | Quy định tài chính / 0,7008 | Có |
| 5 | Dịch vụ thư viện cho sinh viên / 0,6263 | Dịch vụ thư viện cho sinh viên / 0,7920 | Có |

### 3.3. Tác động của metadata filter

Ở câu 5, khi lọc theo `audience=student` và `department=library`, cả ba kết quả của hai chiến lược đều thuộc tài liệu dịch vụ thư viện dành cho sinh viên. Filter giúp loại các chunk từ Registrar và Finance trước khi tính tương tự, nhờ đó tăng precision và khả năng truy vết. Tuy nhiên, filter quá chặt hoặc dùng sai giá trị sẽ làm mất nguồn đúng; do đó chỉ nên lọc trên metadata chắc chắn có trong corpus.

### 3.4. Kết luận chất lượng

Cả hai chiến lược đạt 5/5 câu có chunk liên quan trong top-3. Các câu trả lời tiếng Việt trong demo khớp với gold answer và có thể mở `source_url` để kiểm chứng. Recursive có lợi thế ở câu hỏi thư viện và điểm trung bình, trong khi FixedSize cao hơn nhẹ ở câu hỏi trạng thái đăng ký và hỗ trợ tài chính. Kết quả cho thấy không có một chiến lược thắng tuyệt đối trên mọi query; lựa chọn phụ thuộc cấu trúc tài liệu và yêu cầu chi phí.

## 4. Demo, phân tích lỗi và bài học nhóm

### 4.1. Giao diện demo

Nhóm xây dựng giao diện HTML/CSS/JavaScript chạy tại `http://localhost:8000`, backend là `demo_server.py`. Demo cho phép:

- chọn LocalEmbedder hoặc mock embedding;
- thay đổi FixedSize/Recursive, `chunk_size` và `overlap`;
- nhập câu hỏi hoặc chọn một trong 5 benchmark tiếng Việt;
- bật metadata filter theo đối tượng và đơn vị;
- xem nhật ký các lời gọi `load_documents`, chunker, `build_knowledge_base`, `EmbeddingStore.search` và `KnowledgeBaseAgent.answer`;
- xem top-3 chunk, score, metadata, URL nguồn và prompt/context đưa vào tác tử.

### 4.2. Failure case

Câu hỏi ngoài benchmark **“Tôi cần làm gì trên cổng sinh viên?”** là một failure case do quá mơ hồ. Với Recursive và LocalEmbedder, top-1 lại là `vinuni-library-access-services-policy` với score 0,4433, không phải tài liệu cổng sinh viên hoặc đăng ký học phần. Nguyên nhân là câu hỏi không nêu hành động, học kỳ hay dịch vụ cụ thể nên embedding không có đủ tín hiệu phân biệt.

Cách cải thiện:

1. Yêu cầu người dùng làm rõ mục đích, ví dụ “Tôi đăng ký học phần trên cổng sinh viên như thế nào?”.
2. Thêm metadata `category=course-registration` hoặc `department=registrar` khi ý định đã rõ.
3. Đặt ngưỡng score/margin; nếu độ tin cậy thấp thì không trả lời chắc chắn.

### 4.3. Bài học nhóm

- Chất lượng corpus và metadata ảnh hưởng trực tiếp đến retrieval, không chỉ riêng model embedding.
- Heading-aware chunking giúp giữ nguyên cấu trúc điều khoản, nhưng làm tăng số vector.
- Metadata filter tăng precision rõ rệt khi câu hỏi có đối tượng hoặc đơn vị cụ thể.
- Cần hiển thị evidence, score và nguồn để người dùng kiểm chứng thay vì chỉ đưa ra câu trả lời cuối.
- Với câu hỏi mơ hồ, hệ thống nên hỏi lại thay vì cố tạo một câu trả lời có vẻ chắc chắn.

Nếu tiếp tục phát triển, nhóm sẽ bổ sung ngưỡng độ tin cậy, cơ chế hỏi lại, metadata `topic`, và thêm tài liệu về học bổng hoặc academic catalog để tăng độ phủ.

## Tự đánh giá phần nhóm

| Tiêu chí | Điểm tự đánh giá |
|---|---:|
| Lựa chọn tài liệu | 10 / 10 |
| Thiết kế chiến lược | 15 / 15 |
| Chất lượng truy xuất | 10 / 10 |
| Demo và phân tích lỗi | 5 / 5 |
| **Tổng** | **40 / 40** |

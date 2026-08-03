# Báo cáo cá nhân — Lab 7: Embedding & Vector Store

**Họ tên:** Lương Đăng Doanh
**Ngày:** 2026-08-03

## 1. Khởi động

### Cosine similarity

Cosine cao nghĩa là hai embedding cùng hướng; với text, điều đó thường biểu thị hai câu nói về ý gần nhau, dù độ dài hay từ dùng có thể khác. Ví dụ cao: “Sinh viên đăng ký học phần trên SIS” và “Người học dùng cổng SIS để đăng ký môn.” Ví dụ thấp: “Thư viện cho mượn tối đa ba tài liệu” và “Cổng Spring 2026 mở lúc 14:00.”

Cosine được ưu tiên vì nó đo góc giữa hai vector nên ít bị ảnh hưởng bởi độ lớn vector. Với embedding văn bản đã chuẩn hóa, hướng biểu diễn nội dung/ý nghĩa thường quan trọng hơn độ dài kiểu Euclid.

### Bài toán chunking

Với `chunk_size=500`, `overlap=50`: `ceil((10.000 - 50) / (500 - 50)) = ceil(22,11) = 23` chunks. Khi overlap tăng thành 100: `ceil((10.000 - 100) / (500 - 100)) = ceil(24,75) = 25` chunks. Overlap lớn hơn giữ lại câu/ý nằm ở ranh giới hai chunk, đổi lại tăng số vector, chi phí lưu trữ và khả năng trả về thông tin lặp.

## 2. Hướng tiếp cận của tôi

`SentenceChunker` tách ở khoảng trắng sau `.`, `!`, `?`, giữ dấu câu với câu trước rồi gom tối đa số câu đã cấu hình. Văn bản rỗng và khoảng trắng dư được xử lý thành danh sách rỗng/chunk đã chuẩn hóa.

`RecursiveChunker` thử lần lượt `\n\n`, `\n`, `. `, khoảng trắng rồi cắt theo ký tự. Mỗi lần nó cố ghép các phần nhỏ vừa kích thước; phần quá dài được gọi đệ quy với separator thấp ưu tiên hơn. Base case là text đã vừa `chunk_size` hoặc hết separator.

`compute_similarity` dùng `dot(a,b) / (||a|| × ||b||)` và trả `0.0` cho vector có độ lớn bằng 0. `ChunkingStrategyComparator` chạy ba chunker, trả số chunk, độ dài trung bình và các chunk để có thể kiểm tra mạch lạc.

`EmbeddingStore` tạo record chuẩn gồm id, content, metadata (bổ sung `doc_id`) và embedding. Store dùng ChromaDB khi khả dụng, nếu không thì in-memory; tìm kiếm nhúng query, tính dot product, sắp giảm dần theo score. `search_with_filter` lọc metadata trước rồi mới xếp hạng; `delete_document` xóa mọi record có `metadata.doc_id` phù hợp.

`KnowledgeBaseAgent.answer` lấy top-k chunk, ghi rõ nguồn của từng chunk vào context và yêu cầu LLM chỉ trả lời dựa trên context; nếu không đủ dữ liệu phải nói rõ. Cách này giúp kiểm tra grounding thay vì để LLM suy đoán.

## 3. Hoàn thiện code

Kết quả chạy `python -m pytest tests -v`:

```text
python -m pytest tests -v
===================================================================== test session starts ======================================================================
platform win32 -- Python 3.12.13, pytest-9.1.1, pluggy-1.6.0 -- C:\Users\Admin\anaconda3\envs\vinuni\python.exe
cachedir: .pytest_cache
rootdir: D:\Data\doanh\Doanh\vinuni\lab\Day07-2A202601209-LuongDangDoanh
plugins: anyio-4.14.2, langsmith-0.10.10, asyncio-1.4.0
asyncio: mode=Mode.STRICT, debug=False, asyncio_default_fixture_loop_scope=None, asyncio_default_test_loop_scope=function
collected 42 items                                                                                                                                              

tests/test_solution.py::TestProjectStructure::test_root_main_entrypoint_exists PASSED                                                                     [  2%]
tests/test_solution.py::TestProjectStructure::test_src_package_exists PASSED                                                                              [  4%]
tests/test_solution.py::TestClassBasedInterfaces::test_chunker_classes_exist PASSED                                                                       [  7%]
tests/test_solution.py::TestClassBasedInterfaces::test_mock_embedder_exists PASSED                                                                        [  9%]
tests/test_solution.py::TestFixedSizeChunker::test_chunks_respect_size PASSED                                                                             [ 11%]
tests/test_solution.py::TestFixedSizeChunker::test_correct_number_of_chunks_no_overlap PASSED                                                             [ 14%]
tests/test_solution.py::TestFixedSizeChunker::test_empty_text_returns_empty_list PASSED                                                                   [ 16%]
tests/test_solution.py::TestFixedSizeChunker::test_no_overlap_no_shared_content PASSED                                                                    [ 19%]
tests/test_solution.py::TestFixedSizeChunker::test_overlap_creates_shared_content PASSED                                                                  [ 21%]
tests/test_solution.py::TestFixedSizeChunker::test_returns_list PASSED                                                                                    [ 23%]
tests/test_solution.py::TestFixedSizeChunker::test_single_chunk_if_text_shorter PASSED                                                                    [ 26%]
tests/test_solution.py::TestSentenceChunker::test_chunks_are_strings PASSED                                                                               [ 28%]
tests/test_solution.py::TestSentenceChunker::test_respects_max_sentences PASSED                                                                           [ 30%]
tests/test_solution.py::TestSentenceChunker::test_returns_list PASSED                                                                                     [ 33%]
tests/test_solution.py::TestSentenceChunker::test_single_sentence_max_gives_many_chunks PASSED                                                            [ 35%]
tests/test_solution.py::TestRecursiveChunker::test_chunks_within_size_when_possible PASSED                                                                [ 38%]
tests/test_solution.py::TestRecursiveChunker::test_empty_separators_falls_back_gracefully PASSED                                                          [ 40%]
tests/test_solution.py::TestRecursiveChunker::test_handles_double_newline_separator PASSED                                                                [ 42%]
tests/test_solution.py::TestRecursiveChunker::test_returns_list PASSED                                                                                    [ 45%]
tests/test_solution.py::TestEmbeddingStore::test_add_documents_increases_size PASSED                                                                      [ 47%]
tests/test_solution.py::TestEmbeddingStore::test_add_more_increases_further PASSED                                                                        [ 50%]
tests/test_solution.py::TestEmbeddingStore::test_initial_size_is_zero PASSED                                                                              [ 52%]
tests/test_solution.py::TestEmbeddingStore::test_search_results_have_content_key PASSED                                                                   [ 54%]
tests/test_solution.py::TestEmbeddingStore::test_search_results_have_score_key PASSED                                                                     [ 57%]
tests/test_solution.py::TestEmbeddingStore::test_search_results_sorted_by_score_descending PASSED                                                         [ 59%]
tests/test_solution.py::TestEmbeddingStore::test_search_returns_at_most_top_k PASSED                                                                      [ 61%]
tests/test_solution.py::TestEmbeddingStore::test_search_returns_list PASSED                                                                               [ 64%]
tests/test_solution.py::TestKnowledgeBaseAgent::test_answer_non_empty PASSED                                                                              [ 66%]
tests/test_solution.py::TestKnowledgeBaseAgent::test_answer_returns_string PASSED                                                                         [ 69%]
tests/test_solution.py::TestComputeSimilarity::test_identical_vectors_return_1 PASSED                                                                     [ 71%]
tests/test_solution.py::TestComputeSimilarity::test_opposite_vectors_return_minus_1 PASSED                                                                [ 73%]
tests/test_solution.py::TestComputeSimilarity::test_orthogonal_vectors_return_0 PASSED                                                                    [ 76%]
tests/test_solution.py::TestComputeSimilarity::test_zero_vector_returns_0 PASSED                                                                          [ 78%]
tests/test_solution.py::TestCompareChunkingStrategies::test_counts_are_positive PASSED                                                                    [ 80%]
tests/test_solution.py::TestCompareChunkingStrategies::test_each_strategy_has_count_and_avg_length PASSED                                                 [ 83%]
tests/test_solution.py::TestCompareChunkingStrategies::test_returns_three_strategies PASSED                                                               [ 85%]
tests/test_solution.py::TestEmbeddingStoreSearchWithFilter::test_filter_by_department PASSED                                                              [ 88%]
tests/test_solution.py::TestEmbeddingStoreSearchWithFilter::test_no_filter_returns_all_candidates PASSED                                                  [ 90%]
tests/test_solution.py::TestEmbeddingStoreSearchWithFilter::test_returns_at_most_top_k PASSED                                                             [ 92%]
tests/test_solution.py::TestEmbeddingStoreDeleteDocument::test_delete_reduces_collection_size PASSED                                                      [ 95%]
tests/test_solution.py::TestEmbeddingStoreDeleteDocument::test_delete_returns_false_for_nonexistent_doc PASSED                                            [ 97%]
tests/test_solution.py::TestEmbeddingStoreDeleteDocument::test_delete_returns_true_for_existing_doc PASSED  
```

**Số lượng test vượt qua: 42 / 42.** (Có một cảnh báo không tạo được `.pytest_cache` do quyền file Windows; không ảnh hưởng kết quả test.)

## 4. Dự đoán độ tương tự

| Cặp | Câu A / Câu B (rút gọn) | Dự đoán trước chạy | Điểm thực tế* | Đúng? |
|---|---|---:|---:|---|
| 1 | Đăng ký học phần SIS / dùng SIS để đăng ký môn | Cao | 0.8426 | Đúng |
| 2 | Mượn tối đa ba tài liệu / SV ĐH mượn 3 tài liệu trong 2 tuần | Cao | 0.6058 | Đúng |
| 3 | Cổng Spring 2026 mở lúc nào? / hạn ADD là ngày nào? | Trung bình | 0.8180 | Hơi bất ngờ |
| 4 | Hỗ trợ tài chính theo học phí / phòng nhóm cần 2 người | Thấp | 0.2445 | Đúng |
| 5 | Sách quá hạn không gia hạn / cần thẻ hợp lệ vào thư viện | Trung bình | 0.1872 | Thấp hơn dự đoán |

\*Điểm chạy bằng `LocalEmbedder` với model `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`. Cặp 3 cao hơn dự đoán vì cả hai câu cùng nói về mốc học vụ Spring 2026; điều này cho thấy embedding nhận diện miền/ngữ cảnh chung, không chỉ đối sánh câu trả lời giống nhau.

## 5. Kết quả truy xuất của tôi

Corpus gồm 6 tài liệu công khai của VinUni trong `data/k3_university/`. Chiến lược cá nhân là `FixedSizeChunker(chunk_size=300, overlap=50)`, tạo 23 chunk. Bảng dưới là benchmark chạy bằng LocalEmbedder.

| # | Query | Top-1 chunk | Score | Top-3 có chunk liên quan? | Nhận xét |
|---|---|---|---:|---|---|
| 1 | How many items can an undergraduate student borrow and for how long? | `library-undergraduate-services` | 0.5199 | Có (hạng 1) | Chunk top-1 chứa đáp án 3 items/2 weeks. |
| 2 | When did the Spring 2026 SIS registration portal open? | `spring-2026-registration-announcement` | 0.7157 | Có (hạng 1) | Chunk top-1 chứa mốc 14:00 ngày 18/12/2025. |
| 3 | What status confirms that a course is registered? | `summer-2026-portal-announcement` | 0.6611 | Không | Failure case: `course-registration-guide` không vào top-3. |
| 4 | How much is the Educational Development Grant? | `financial-regulations-scholarship` | 0.7070 | Có (hạng 1) | Chunk top-1 chứa mức giảm 35%. |
| 5 | Which students may use a group study room? | `library-undergraduate-services` | 0.5727 | Có (hạng 1) | Filter theo student/library loại nhiễu ngoài phạm vi thư viện. |

Kết quả là **4/5** có chunk liên quan trong top-3. Câu 5 với `metadata_filter={"audience": "student", "department": "library"}` trả toàn bộ top-3 từ `library-undergraduate-services`, cho thấy filter loại nhiễu theo department/audience.

**Failure analysis:** câu 3 dùng các từ chung như “status” và “registered”, nên FixedSize ưu tiên các chunk thông báo portal có nhiều tín hiệu đăng ký hơn chunk hướng dẫn chứa phân biệt `Registered/Selected`. Dùng Recursive theo heading/section đưa đúng tài liệu vào top-3 (hạng 2), nên chiến lược này phù hợp hơn cho policy có cấu trúc.

## Tự đánh giá

| Tiêu chí | Điểm tự đánh giá |
|---|---:|
| Khởi động | 5 / 5 |
| Hướng tiếp cận | 10 / 10 |
| Hoàn thiện code | 30 / 30 |
| Dự đoán similarity | 5 / 5 |
| Kết quả retrieval | 8 / 10 (4/5 top-3 đúng; có failure analysis) |
| **Tổng hiện có thể xác minh** | **58 / 60** |

**Test**
python main.py "Chunking là gì?"
=== Demo pipeline nạp dữ liệu (ingest.build_knowledge_base) ===
Thư mục dữ liệu: data/k3_university
Backend nhúng: mock embeddings fallback
Lưu ý: mock chỉ để chạy thử/unit test và KHÔNG phản ánh chất lượng ngữ nghĩa. Ở Giai đoạn 2, đặt EMBEDDING_PROVIDER=local để so sánh retrieval có ý nghĩa.
Đã nạp 14 chunk vào EmbeddingStore

=== Tìm kiếm (EmbeddingStore.search) ===
Câu hỏi: Chunking là gì?
1. score=0.238 source=data\k3_university\course-registration-guide.md
   # Class schedule and course registration  VinUni's Registrar directs students to the Student Information System (SIS) fo...
2. score=0.222 source=data\k3_university\financial-regulations-scholarship.md
   cial Support, and Educational Development Support may be applied cumulatively, but their total may not exceed **100% of ...
3. score=0.206 source=data\k3_university\library-undergraduate-services.md
   # Undergraduate student library services  The VinUniversity ID is the library card for borrowing materials or equipment....

=== KnowledgeBaseAgent ===
[DEMO LLM] Generated answer from prompt preview: Trả lời câu hỏi chỉ dựa trên ngữ cảnh bên dưới. Nếu ngữ cảnh không đủ, hãy nói rõ là không tìm thấy thông tin.  Ngữ cảnh: [Nguồn: vinuni-course-registration-guide] # Class schedule and course registration  VinUni's Registrar directs students to the Student Information System (SIS) for course registration. The class schedule is updated every semester with the current teaching timetable and room ass...

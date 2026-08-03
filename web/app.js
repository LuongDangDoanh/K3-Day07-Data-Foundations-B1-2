const samples = {
  "Tự nhập câu hỏi": "",
  "Thư viện: số lượng và thời hạn mượn": "Sinh viên đại học được mượn tối đa bao nhiêu tài liệu và trong thời hạn bao lâu?",
  "Đăng ký Spring 2026": "Cổng SIS đăng ký học phần kỳ Spring 2026 mở vào thời điểm nào?",
  "Trạng thái đăng ký hoàn tất": "Trạng thái nào xác nhận một học phần đã được đăng ký thành công?",
  "Hỗ trợ phát triển giáo dục": "Mức Hỗ trợ Phát triển Giáo dục là bao nhiêu?",
  "Phòng học nhóm (có filter)": "Những ai được sử dụng phòng học nhóm của thư viện?"
};
const $ = (id) => document.getElementById(id);
const escapeHtml = (value) => String(value).replace(/[&<>'"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#39;','"':'&quot;'}[c]));

for (const name of Object.keys(samples)) $('benchmark').add(new Option(name, name));
$('benchmark').addEventListener('change', () => {
  const name = $('benchmark').value;
  $('question').value = samples[name];
  if (name.includes('filter')) { $('useFilter').checked = true; $('audience').value = 'student'; $('department').value = 'library'; }
});
for (const [input, output] of [['chunkSize','sizeValue'],['overlap','overlapValue']]) {
  $(input).addEventListener('input', () => $(output).value = $(input).value);
}
$('strategy').addEventListener('change', () => $('overlap').disabled = $('strategy').value === 'recursive');
$('embedding').addEventListener('change', () => $('notice').textContent = $('embedding').value === 'mock' ? 'Mock chỉ để demo luồng. Dùng Local multilingual để đánh giá retrieval.' : 'Local multilingual có thể mất thời gian ở lượt nạp model đầu tiên.');

async function loadCorpus() {
  const response = await fetch('/api/corpus'); const data = await response.json();
  $('corpus').innerHTML = `<strong>Corpus:</strong> ${data.document_count} tài liệu · ${data.character_count.toLocaleString('vi-VN')} ký tự · ${data.documents.map(d => escapeHtml(d.title)).join(' · ')}`;
}
function showResults(data) {
  $('backend').textContent = data.backend; $('chunkCount').textContent = `Đã nạp ${data.chunk_count} chunks.`;
  $('trace').innerHTML = data.trace.map(step => `<li>${escapeHtml(step)}</li>`).join('');
  $('answer').textContent = data.answer; $('prompt').textContent = data.prompt;
  $('results').innerHTML = data.results.length ? data.results.map((r, index) => {
    const m = r.metadata || {}; const url = m.source_url ? `<a href="${escapeHtml(m.source_url)}" target="_blank" rel="noreferrer">Mở nguồn gốc</a>` : '';
    return `<article class="chunk"><h3>#${index + 1} <span class="score">điểm ${Number(r.score).toFixed(4)}</span></h3><p class="meta">mã tài liệu: ${escapeHtml(m.doc_id || r.id)} · đoạn: ${escapeHtml(m.chunk_index ?? '—')} · đơn vị: ${escapeHtml(m.department || '—')}</p><p class="content">${escapeHtml(r.content)}</p><details><summary>Siêu dữ liệu và nguồn</summary><pre>${escapeHtml(JSON.stringify(m, null, 2))}</pre>${url}</details></article>`;
  }).join('') : '<p>Không có chunk khớp metadata filter này.</p>';
}
$('run').addEventListener('click', async () => {
  const question = $('question').value.trim(); if (!question) { $('error').textContent = 'Hãy nhập câu hỏi.'; $('error').classList.remove('hidden'); return; }
  const metadata_filter = {}; if ($('useFilter').checked) { if ($('audience').value) metadata_filter.audience = $('audience').value; if ($('department').value) metadata_filter.department = $('department').value; }
  $('loading').classList.remove('hidden'); $('output').classList.add('hidden'); $('error').classList.add('hidden');
  try {
    const response = await fetch('/api/retrieve', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({question, embedding:$('embedding').value, strategy:$('strategy').value, chunk_size:+$('chunkSize').value, overlap:+$('overlap').value, metadata_filter})});
    const data = await response.json(); if (!response.ok) throw new Error(data.error || 'Không thể chạy retrieval.');
    showResults(data); $('output').classList.remove('hidden');
  } catch (error) { $('error').textContent = error.message; $('error').classList.remove('hidden'); }
  finally { $('loading').classList.add('hidden'); }
});
loadCorpus().catch(() => $('corpus').textContent = 'Không thể đọc corpus. Kiểm tra server.');

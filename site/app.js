'use strict';
(() => {
  const output = document.getElementById('output');
  const form = document.getElementById('terminal-form');
  const input = document.getElementById('cmd');
  const toast = document.getElementById('toast');
  const commands = Object.freeze({
    help: 'help     — danh sách lệnh\nstatus   — trạng thái nghiên cứu\nmodels   — họ mô hình\ncore     — nguyên lý bất biến\naudit    — số liệu CI snapshot\nlicense  — MIT / Long Ngo\nclear    — xóa màn hình',
    status: 'TinyKk v1.0.0-rc1\nLinguistic Core: verified\nFull training / independent benchmark / KK FFI: pending',
    models: 'Nano     396.960\nMicro    2.859.072\nMini     10.009.280\nTiny     29.900.864\nEdge50   49.311.232\n+ Structured Ranker 105.421 tham số. Không phải checkpoint đã nghiệm thu.',
    core: 'F(s) = (O, R, T, S)\n26 / 174 / 8 / 23.363 rows\nĐóng băng ID và ABI, không đóng băng trọng số học được.',
    audit: 'Snapshot: 08/12/2026\nConverter 23/23 | mapping 23.361/23.361\nCI 48002463551: PASS\nSilver test 65/128 (50,78%); không phải benchmark độc lập.',
    license: 'MIT License — Copyright (c) 2026 Long Ngo\nThư viện và dữ liệu bên thứ ba giữ giấy phép riêng.'
  });
  function append(text, cls) {
    const line = document.createElement('div');
    line.className = cls; line.textContent = text;
    output.append(line);
    while (output.childElementCount > 80) output.firstElementChild.remove();
    output.scrollTop = output.scrollHeight;
  }
  function run(value) {
    const cmd = value.trim().toLowerCase();
    if (!cmd) return;
    if (cmd === 'clear') { output.replaceChildren(); return; }
    append('guest@tinykk:~$ ' + cmd, 'entered');
    append(Object.hasOwn(commands, cmd) ? commands[cmd] : 'Lệnh không được hỗ trợ. Gõ help.', 'entry');
  }
  form.addEventListener('submit', e => { e.preventDefault(); run(input.value); input.value = ''; });
  document.querySelectorAll('[data-command]').forEach(b => b.addEventListener('click', () => { run(b.dataset.command); input.focus(); }));
  let timer;
  function notify(message) { toast.textContent=message; clearTimeout(timer); timer=setTimeout(() => { toast.textContent=''; }, 2800); }
  document.querySelectorAll('[data-copy]').forEach(b => b.addEventListener('click', async () => {
    const source = document.getElementById(b.dataset.copy);
    if (!source) return;
    try {
      if (!navigator.clipboard) throw new Error('Clipboard unavailable');
      await navigator.clipboard.writeText(source.textContent.trim());
      notify('Đã sao chép lệnh.');
    } catch {
      const range=document.createRange(); range.selectNodeContents(source);
      const selection=window.getSelection(); selection.removeAllRanges(); selection.addRange(range);
      notify('Đã chọn lệnh. Nhấn Ctrl+C hoặc Cmd+C.');
    }
  }));
})();

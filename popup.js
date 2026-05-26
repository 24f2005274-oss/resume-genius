/* ══════════════════════════════════════════════════
   UTILITIES
   ══════════════════════════════════════════════════ */

let toastTimer;
function showToast(msg, type = '', duration = 2500) {
  const el = document.getElementById('toast');
  el.textContent = msg;
  el.className = `toast${type ? ' ' + type : ''}`;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { el.className = 'toast hidden'; }, duration);
}

function escapeHtml(s) {
  return String(s)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');
}

/* ══════════════════════════════════════════════════
   TAB NAVIGATION
   ══════════════════════════════════════════════════ */

document.querySelectorAll('.tab-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById('tab-' + btn.dataset.tab).classList.add('active');
  });
});

/* ══════════════════════════════════════════════════
   PROFILE
   ══════════════════════════════════════════════════ */

chrome.storage.local.get('userProfile', ({ userProfile }) => {
  if (!userProfile) return;
  document.getElementById('first-name').value = userProfile.firstName || '';
  document.getElementById('last-name').value  = userProfile.lastName  || '';
  document.getElementById('email').value      = userProfile.email     || '';
  document.getElementById('phone').value      = userProfile.phone     || '';
  document.getElementById('salary').value     = userProfile.salary    || '';
  document.getElementById('location').value   = userProfile.location  || '';
});

document.getElementById('save-profile').addEventListener('click', () => {
  const profile = {
    firstName: document.getElementById('first-name').value.trim(),
    lastName:  document.getElementById('last-name').value.trim(),
    email:     document.getElementById('email').value.trim(),
    phone:     document.getElementById('phone').value.trim(),
    salary:    document.getElementById('salary').value.trim(),
    location:  document.getElementById('location').value.trim(),
  };
  chrome.storage.local.set({ userProfile: profile }, () => {
    showToast('Profile saved!', 'success');
  });
});

document.getElementById('autofill-btn').addEventListener('click', () => {
  // Query all tabs — the extension runs as a detached window, not the active tab
  chrome.tabs.query({ active: true }, tabs => {
    // Pick the first tab that isn't a chrome:// or extension:// URL
    const target = tabs.find(t => t.url && !t.url.startsWith('chrome') && !t.url.startsWith('chrome-extension'));
    if (!target) {
      showToast('No job page found — switch to a job application tab first', 'error', 3500);
      return;
    }
    chrome.tabs.sendMessage(target.id, { message: 'fill' }, () => {
      if (chrome.runtime.lastError) {
        showToast('Could not fill — try refreshing that page first', 'error', 3500);
      } else {
        showToast('Filling form on the job page…', 'success');
      }
    });
  });
});

/* ══════════════════════════════════════════════════
   DOCX TEXT EXTRACTION
   Uses the ZIP Central Directory (end of file) so
   compressed sizes are always correct — even when
   Microsoft Word sets flag bit 3 (data descriptors),
   which makes local-header compressedSize = 0.
   ══════════════════════════════════════════════════ */

async function extractDocxText(file) {
  const buf   = await file.arrayBuffer();
  const bytes = new Uint8Array(buf);
  const view  = new DataView(buf);
  const len   = bytes.length;

  // ── 1. Find End of Central Directory (EOCD) record ──
  // Signature 0x06054b50, searched from the end.
  let eocdOff = -1;
  const searchStart = Math.max(0, len - 65558); // max comment is 65535 bytes
  for (let i = len - 22; i >= searchStart; i--) {
    if (view.getUint32(i, true) === 0x06054b50) { eocdOff = i; break; }
  }
  if (eocdOff < 0) return '';

  const cdOffset = view.getUint32(eocdOff + 16, true); // start of central directory
  const cdCount  = view.getUint16(eocdOff + 8,  true); // total entries

  // ── 2. Walk Central Directory entries ──
  // Central dir always has correct compressedSize (unlike local headers with flag bit 3).
  let cdPos = cdOffset;
  for (let i = 0; i < cdCount; i++) {
    if (cdPos + 46 > len) break;
    if (view.getUint32(cdPos, true) !== 0x02014b50) break; // central dir signature

    const compression    = view.getUint16(cdPos + 10, true);
    const compressedSz   = view.getUint32(cdPos + 20, true);
    const nameLen        = view.getUint16(cdPos + 28, true);
    const extraLen       = view.getUint16(cdPos + 30, true);
    const commentLen     = view.getUint16(cdPos + 32, true);
    const localOffset    = view.getUint32(cdPos + 42, true);
    const entryName      = new TextDecoder().decode(bytes.subarray(cdPos + 46, cdPos + 46 + nameLen));

    if (entryName === 'word/document.xml') {
      // ── 3. Jump to local file header to find where data starts ──
      // Local header: 30 fixed bytes + local nameLen + local extraLen, then data.
      // (Local extra field can differ from central extra field — use local values.)
      const localNameLen  = view.getUint16(localOffset + 26, true);
      const localExtraLen = view.getUint16(localOffset + 28, true);
      const dataStart     = localOffset + 30 + localNameLen + localExtraLen;
      const compressed    = bytes.subarray(dataStart, dataStart + compressedSz);

      // ── 4. Decompress ──
      let xmlBytes;
      if (compression === 0) {
        xmlBytes = compressed;
      } else {
        // Method 8 = raw DEFLATE (no zlib header)
        try {
          const ds     = new DecompressionStream('deflate-raw');
          const writer = ds.writable.getWriter();
          writer.write(new Uint8Array(compressed)); // copy to avoid detached-buffer errors
          writer.close();
          const reader = ds.readable.getReader();
          const chunks = [];
          while (true) {
            const { done, value } = await reader.read();
            if (done) break;
            chunks.push(value);
          }
          const total = chunks.reduce((n, c) => n + c.length, 0);
          xmlBytes = new Uint8Array(total);
          let pos = 0;
          for (const c of chunks) { xmlBytes.set(c, pos); pos += c.length; }
        } catch {
          return '';
        }
      }

      // ── 5. Extract text from <w:t> XML elements ──
      const xml   = new TextDecoder().decode(xmlBytes);
      const texts = [];
      const re    = /<w:t(?:\s[^>]*)?>([^<]*)<\/w:t>/g;
      let m;
      while ((m = re.exec(xml)) !== null) {
        if (m[1].trim()) texts.push(m[1]);
      }
      return texts.join(' ').replace(/\s+/g, ' ').trim();
    }

    cdPos += 46 + nameLen + extraLen + commentLen;
  }
  return '';
}

/* ══════════════════════════════════════════════════
   RESUME FILE UPLOAD
   ══════════════════════════════════════════════════ */

const fileDropZone = document.getElementById('file-drop');
const fileInput    = document.getElementById('resume-upload');
const fileLabel    = document.getElementById('file-label');

fileDropZone.addEventListener('click', () => fileInput.click());

fileDropZone.addEventListener('dragover', e => {
  e.preventDefault();
  fileDropZone.classList.add('drag-over');
});

fileDropZone.addEventListener('dragleave', () => fileDropZone.classList.remove('drag-over'));

fileDropZone.addEventListener('drop', e => {
  e.preventDefault();
  fileDropZone.classList.remove('drag-over');
  const f = e.dataTransfer.files[0];
  if (f) processResumeFile(f).catch(err => showToast('Error: ' + err.message, 'error', 4000));
});

fileInput.addEventListener('change', () => {
  if (fileInput.files[0]) {
    processResumeFile(fileInput.files[0]).catch(err => {
      console.error('Resume upload failed:', err);
      showToast('Upload failed: ' + err.message, 'error', 4000);
      fileLabel.textContent = 'Click or drag & drop your .docx';
      fileDropZone.classList.remove('has-file');
    });
    // Reset so picking the same file again re-fires the change event
    fileInput.value = '';
  }
});

function readFileAsDataURL(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload  = e   => resolve(e.target.result);
    reader.onerror = ()  => reject(new Error('Could not read file'));
    reader.readAsDataURL(file);
  });
}

function setStorage(items) {
  return new Promise((resolve, reject) => {
    chrome.storage.local.set(items, () => {
      const err = chrome.runtime.lastError;
      if (err) reject(new Error(err.message || 'Storage write failed'));
      else resolve();
    });
  });
}

async function processResumeFile(file) {
  if (!file.name.toLowerCase().endsWith('.docx')) {
    showToast('Please upload a .docx file', 'error');
    return;
  }

  // dataURL is ~33% larger than the binary; chrome.storage.local default
  // quota is ~10 MB, so cap at ~7 MB raw to leave headroom.
  if (file.size > 7 * 1024 * 1024) {
    showToast('File too large — please use a CV under 7 MB', 'error', 4000);
    return;
  }

  fileLabel.textContent = '⏳ Reading ' + file.name + '…';
  fileDropZone.classList.remove('has-file');

  // Store as dataURL so content.js can attach it to file inputs on job pages
  try {
    const dataURL = await readFileAsDataURL(file);
    await setStorage({
      resume: { name: file.name, type: file.type, content: dataURL }
    });
  } catch (err) {
    console.error('Resume save failed:', err);
    fileLabel.textContent = 'Click or drag & drop your .docx';
    showToast('Could not save file: ' + err.message, 'error', 4000);
    return;
  }

  // Extract plain text for AI analysis
  try {
    const text = await extractDocxText(file);
    if (text && text.length > 20) {
      document.getElementById('resume-text').value = text;
      fileLabel.textContent = '✅ ' + file.name;
      fileDropZone.classList.add('has-file');
      showToast('Resume text extracted — ' + text.split(' ').length + ' words', 'success');
    } else {
      fileLabel.textContent = '📄 ' + file.name + ' (paste text manually)';
      fileDropZone.classList.add('has-file');
      showToast('File saved for autofill. Paste resume text in the box below for AI.', 'info', 4000);
    }
  } catch (err) {
    console.error('Text extraction failed:', err);
    fileLabel.textContent = '📄 ' + file.name + ' (paste text manually)';
    fileDropZone.classList.add('has-file');
    showToast('Saved for autofill. Could not extract text — paste it manually.', 'info', 4000);
  }
}

/* ══════════════════════════════════════════════════
   AI PROVIDER SELECTION
   ══════════════════════════════════════════════════ */

const PROVIDER_HINTS = {
  free:   'No API key needed — uses smart local analysis.',
  groq:   'Free at console.groq.com — uses Llama 3.',
  gemini: 'Free at aistudio.google.com — uses Gemini Flash.',
  openai: 'Paid — get key at platform.openai.com.',
  claude: 'Paid — get key at console.anthropic.com.',
};

const providerSel  = document.getElementById('api-provider');
const apiKeyWrap   = document.getElementById('api-key-wrap');
const providerHint = document.getElementById('provider-hint');

function refreshProviderUI() {
  const p = providerSel.value;
  apiKeyWrap.style.display = p === 'free' ? 'none' : 'flex';
  providerHint.textContent = PROVIDER_HINTS[p] || '';

  if (p !== 'free') {
    chrome.storage.local.get(p + '_apiKey', data => {
      document.getElementById('api-key').value = data[p + '_apiKey'] || '';
    });
  }
}

// Restore last-used provider
chrome.storage.local.get('lastProvider', data => {
  if (data.lastProvider) providerSel.value = data.lastProvider;
  refreshProviderUI();
});

providerSel.addEventListener('change', () => {
  chrome.storage.local.set({ lastProvider: providerSel.value });
  refreshProviderUI();
});

document.getElementById('save-api-key').addEventListener('click', () => {
  const p   = providerSel.value;
  const key = document.getElementById('api-key').value.trim();
  if (!key) { showToast('Enter an API key first', 'error'); return; }
  chrome.storage.local.set({ [p + '_apiKey']: key }, () => {
    showToast('API key saved!', 'success');
  });
});

/* ══════════════════════════════════════════════════
   FREE LOCAL PROVIDER (JS port of Python LocalProvider)
   ══════════════════════════════════════════════════ */

const STOP_WORDS = new Set([
  'the','a','an','and','or','but','in','on','at','to','for','of','with',
  'is','are','was','were','be','been','being','have','has','had',
  'do','does','did','will','would','could','should','may','might',
  'can','that','this','it','i','you','he','she','we','they','your',
  'our','their','its','from','by','into','out','up','down','over',
  'about','as','if','so','then','than','because','when','where','how',
  'what','which','who','not','no','nor','but','also','just','very',
  'each','some','such','any','all','both','more','most','other',
]);

const WEAK_VERBS = [
  [/\bwas responsible for\b/gi,  'led'],
  [/\bresponsible for\b/gi,       'owned'],
  [/\bwas in charge of\b/gi,      'directed'],
  [/\bin charge of\b/gi,          'managed'],
  [/\bhelped to\b/gi,             'enabled'],
  [/\bhelped with\b/gi,           'contributed to'],
  [/\bhelped\b/gi,                'supported'],
  [/\bworked on\b/gi,             'engineered'],
  [/\bworked with\b/gi,           'collaborated with'],
  [/\bworked\b/gi,                'delivered'],
  [/\bassisted with\b/gi,         'contributed to'],
  [/\bassisted\b/gi,              'supported'],
  [/\bparticipated in\b/gi,       'contributed to'],
  [/\bdid\b/gi,                   'executed'],
  [/\bmade\b/gi,                  'built'],
  [/\bhandled\b/gi,               'managed'],
  [/\bused\b/gi,                  'leveraged'],
  [/\bwrote\b/gi,                 'authored'],
  [/\bfixed\b/gi,                 'resolved'],
  [/\bgot\b/gi,                   'achieved'],
  [/\btried to\b/gi,              'worked to'],
  [/\bdealt with\b/gi,            'navigated'],
  [/\bran\b/gi,                   'executed'],
  [/\bhelp\b/gi,                  'support'],
  [/\bassist\b/gi,                'spearhead'],
];

function extractKeywords(text) {
  const words = text.toLowerCase().match(/\b[a-z][a-z0-9+#.]{2,}\b/g) || [];
  const freq  = {};
  words.forEach(w => { if (!STOP_WORDS.has(w)) freq[w] = (freq[w] || 0) + 1; });
  return Object.entries(freq)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 15)
    .map(([w]) => w);
}

function tailorLocal(resumeText, jobDescription) {
  const suggestions = [];
  const lines = resumeText.split('\n');

  // Strategy 1: Replace weak verbs line-by-line
  for (const line of lines) {
    if (!line.trim() || line.trim().length < 15) continue;
    let improved = line;
    let changed  = false;
    for (const [re, strong] of WEAK_VERBS) {
      const before = improved;
      improved = improved.replace(re, match => {
        const firstChar = match[0];
        const isUpper   = firstChar === firstChar.toUpperCase() && /[A-Z]/.test(firstChar);
        return isUpper ? strong.charAt(0).toUpperCase() + strong.slice(1) : strong;
      });
      if (improved !== before) { changed = true; break; }
    }
    if (changed) suggestions.push({ original: line.trim(), suggested: improved.trim(), type: 'verb' });
    if (suggestions.length >= 8) break;
  }

  // Strategy 2: Keywords from JD missing in resume
  const topKeywords  = extractKeywords(jobDescription);
  const resumeLower  = resumeText.toLowerCase();
  const missing      = topKeywords.filter(kw => !resumeLower.includes(kw));

  if (missing.length > 0) {
    suggestions.push({
      original:  '⚠️ Keywords in the JD not found in your resume',
      suggested: 'Add these: ' + missing.slice(0, 10).join(' · '),
      type:      'keyword',
    });
  }

  if (suggestions.length === 0) {
    suggestions.push({
      original:  'No obvious weak-verb improvements found',
      suggested: 'Your wording looks strong! Try Groq or Gemini for deeper AI analysis.',
      type:      'keyword',
    });
  }

  return { type: 'changes', data: suggestions };
}

/* ══════════════════════════════════════════════════
   AI API PROVIDERS
   ══════════════════════════════════════════════════ */

const SYSTEM_PROMPT =
  'You are an expert resume writer. When given a resume and a job description, ' +
  'rewrite the resume to be tailored for that specific job. Keep the same structure ' +
  'and format but optimize the language, naturally incorporate relevant keywords, ' +
  'strengthen action verbs, and highlight matching experience. ' +
  'Return ONLY the tailored resume text — no commentary, no headings, no explanations.';

async function tailorGemini(resumeText, jd, apiKey) {
  const prompt =
    `RESUME:\n${resumeText}\n\nJOB DESCRIPTION:\n${jd}\n\nReturn only the tailored resume.`;

  const res = await fetch(
    `https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key=${apiKey}`,
    {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        contents: [{ parts: [{ text: SYSTEM_PROMPT + '\n\n' + prompt }] }],
        generationConfig: { maxOutputTokens: 2048, temperature: 0.6 },
      }),
    }
  );
  if (!res.ok) {
    const e = await res.json().catch(() => ({}));
    throw new Error(e.error?.message || `Gemini error ${res.status}`);
  }
  const data = await res.json();
  return { type: 'full', data: data.candidates[0].content.parts[0].text };
}

async function tailorGroq(resumeText, jd, apiKey) {
  const res = await fetch('https://api.groq.com/openai/v1/chat/completions', {
    method:  'POST',
    headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${apiKey}` },
    body: JSON.stringify({
      model:    'llama3-8b-8192',
      messages: [
        { role: 'system', content: SYSTEM_PROMPT },
        { role: 'user',   content: `RESUME:\n${resumeText}\n\nJOB DESCRIPTION:\n${jd}` },
      ],
      max_tokens:  2048,
      temperature: 0.6,
    }),
  });
  if (!res.ok) {
    const e = await res.json().catch(() => ({}));
    throw new Error(e.error?.message || `Groq error ${res.status}`);
  }
  const data = await res.json();
  return { type: 'full', data: data.choices[0].message.content };
}

async function tailorOpenAI(resumeText, jd, apiKey) {
  const res = await fetch('https://api.openai.com/v1/chat/completions', {
    method:  'POST',
    headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${apiKey}` },
    body: JSON.stringify({
      model:    'gpt-3.5-turbo',
      messages: [
        { role: 'system', content: SYSTEM_PROMPT },
        { role: 'user',   content: `RESUME:\n${resumeText}\n\nJOB DESCRIPTION:\n${jd}` },
      ],
      max_tokens:  2048,
      temperature: 0.6,
    }),
  });
  if (!res.ok) {
    const e = await res.json().catch(() => ({}));
    throw new Error(e.error?.message || `OpenAI error ${res.status}`);
  }
  const data = await res.json();
  return { type: 'full', data: data.choices[0].message.content };
}

async function tailorClaude(resumeText, jd, apiKey) {
  const res = await fetch('https://api.anthropic.com/v1/messages', {
    method:  'POST',
    headers: {
      'Content-Type':                          'application/json',
      'x-api-key':                             apiKey,
      'anthropic-version':                     '2023-06-01',
      'anthropic-dangerous-direct-browser-access': 'true',
    },
    body: JSON.stringify({
      model:      'claude-haiku-4-5-20251001',
      max_tokens: 2048,
      system:     SYSTEM_PROMPT,
      messages: [
        {
          role:    'user',
          content: `RESUME:\n${resumeText}\n\nJOB DESCRIPTION:\n${jd}\n\nReturn only the tailored resume.`,
        },
      ],
    }),
  });
  if (!res.ok) {
    const e = await res.json().catch(() => ({}));
    throw new Error(e.error?.message || `Claude error ${res.status}`);
  }
  const data = await res.json();
  return { type: 'full', data: data.content[0].text };
}

/* ══════════════════════════════════════════════════
   TAILOR BUTTON — main orchestrator
   ══════════════════════════════════════════════════ */

document.getElementById('tailor-btn').addEventListener('click', async () => {
  const resumeText = document.getElementById('resume-text').value.trim();
  const jd         = document.getElementById('job-description').value.trim();

  if (!resumeText) { showToast('Add your resume text first', 'error'); return; }
  if (!jd)         { showToast('Paste a job description', 'error');    return; }

  const provider = providerSel.value;
  const btn      = document.getElementById('tailor-btn');
  const btnText  = document.getElementById('tailor-btn-text');

  // Loading state
  btn.disabled     = true;
  btnText.innerHTML = '<span class="spinner"></span> Tailoring…';
  document.getElementById('tailor-result').classList.add('hidden');
  document.getElementById('changes-card').classList.add('hidden');

  try {
    let result;

    if (provider === 'free') {
      result = tailorLocal(resumeText, jd);
    } else {
      const key = document.getElementById('api-key').value.trim();
      if (!key) { showToast('Enter your API key above', 'error'); return; }

      if      (provider === 'groq')   result = await tailorGroq(resumeText, jd, key);
      else if (provider === 'gemini') result = await tailorGemini(resumeText, jd, key);
      else if (provider === 'openai') result = await tailorOpenAI(resumeText, jd, key);
      else if (provider === 'claude') result = await tailorClaude(resumeText, jd, key);
    }

    if (result.type === 'full') {
      document.getElementById('result-text').value = result.data;
      document.getElementById('tailor-result').classList.remove('hidden');
    } else {
      renderChanges(result.data);
      document.getElementById('changes-card').classList.remove('hidden');
    }

    showToast('Done!', 'success');
  } catch (err) {
    showToast('Error: ' + err.message, 'error', 5000);
  } finally {
    btn.disabled    = false;
    btnText.textContent = '✨ Tailor My Resume';
  }
});

function renderChanges(changes) {
  const container = document.getElementById('changes-content');
  const badge     = document.getElementById('changes-count');
  container.innerHTML = '';
  badge.textContent   = changes.length + ' tips';

  changes.forEach(c => {
    const el = document.createElement('div');
    el.className = 'change-item' + (c.type === 'keyword' ? ' keyword-tip' : '');
    el.innerHTML =
      `<div class="change-original">${escapeHtml(c.original)}</div>` +
      `<div class="change-suggested">${escapeHtml(c.suggested)}</div>`;
    container.appendChild(el);
  });
}

document.getElementById('copy-result').addEventListener('click', () => {
  const text = document.getElementById('result-text').value;
  navigator.clipboard.writeText(text)
    .then(() => showToast('Copied to clipboard!', 'success'))
    .catch(() => showToast('Copy failed — select text manually', 'error'));
});

/* ══════════════════════════════════════════════════
   JOB TRACKER
   ══════════════════════════════════════════════════ */

const STATUS_BADGE = {
  Applied:   'badge-applied',
  Interview: 'badge-interview',
  Offer:     'badge-offer',
  Rejected:  'badge-rejected',
};

function loadJobs() {
  chrome.storage.local.get({ appliedJobs: [] }, ({ appliedJobs }) => {
    const tbody  = document.getElementById('jobs-tbody');
    const noJobs = document.getElementById('no-jobs');
    tbody.innerHTML = '';

    if (appliedJobs.length === 0) {
      noJobs.style.display = 'block';
      return;
    }
    noJobs.style.display = 'none';

    appliedJobs.slice().reverse().forEach(job => {
      const tr = document.createElement('tr');
      const badgeClass = STATUS_BADGE[job.status] || 'badge-applied';
      const companyCell = job.link
        ? `<a href="${escapeHtml(job.link)}" target="_blank" style="color:#4f46e5;text-decoration:none">${escapeHtml(job.company)}</a>`
        : escapeHtml(job.company);
      tr.innerHTML =
        `<td>${companyCell}</td>` +
        `<td>${escapeHtml(job.role)}</td>` +
        `<td><span class="badge-status ${badgeClass}">${escapeHtml(job.status)}</span></td>` +
        `<td>${escapeHtml(job.date)}</td>`;
      tbody.appendChild(tr);
    });
  });
}

document.getElementById('add-job').addEventListener('click', () => {
  const company = document.getElementById('company-name').value.trim();
  const role    = document.getElementById('role-title').value.trim();
  if (!company || !role) { showToast('Enter company and role', 'error'); return; }

  const job = {
    company,
    role,
    link:   document.getElementById('job-link').value.trim(),
    status: document.getElementById('job-status').value,
    date:   new Date().toLocaleDateString(),
  };

  chrome.storage.local.get({ appliedJobs: [] }, ({ appliedJobs }) => {
    appliedJobs.push(job);
    chrome.storage.local.set({ appliedJobs }, () => {
      loadJobs();
      document.getElementById('company-name').value = '';
      document.getElementById('role-title').value   = '';
      document.getElementById('job-link').value      = '';
      showToast('Job added!', 'success');
    });
  });
});

// Initial load
loadJobs();

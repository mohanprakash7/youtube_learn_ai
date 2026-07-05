import { API_BASE_URL } from './config.js';

const fileInput = document.getElementById("fileInput");
const fileNameDisplay = document.getElementById("fileName");

const STEPS = [
  { key: 'download', icon: '⬇️', label: 'Download' },
  { key: 'upload',   icon: '📤', label: 'Upload'   },
  { key: 'transcribe', icon: '🎙️', label: 'Transcribe' },
  { key: 'summarize',  icon: '🧠', label: 'Summarize'  },
  { key: 'pdf',        icon: '📄', label: 'PDF'        },
  { key: 'complete',   icon: '✅', label: 'Done'       },
];

fileInput.addEventListener('change', (e) => {
  if (e.target.files.length > 0) {
    const file = e.target.files[0];
    fileNameDisplay.textContent = `Selected: ${file.name} (${(file.size / 1024 / 1024).toFixed(2)} MB)`;
  }
});

function initProgressUI(isUpload) {
  const container = document.querySelector('.progress-container');
  const stepsEl = document.getElementById('progressSteps');
  container.style.display = 'block';
  stepsEl.innerHTML = STEPS
    .filter(s => isUpload ? s.key !== 'download' : s.key !== 'upload')
    .map(s => `<div class="progress-step" id="step-${s.key}"><span class="step-icon">${s.icon}</span>${s.label}</div>`)
    .join('');
}

function updateProgress(step, percentage, msg) {
  document.getElementById('progressFill').style.width = percentage + '%';
  document.getElementById('progressPct').textContent = percentage + '%';
  document.getElementById('progressMsg').textContent = msg;

  // Mark previous steps done, current active
  const stepOrder = STEPS.map(s => s.key);
  const currentIdx = stepOrder.indexOf(step);
  STEPS.forEach((s, i) => {
    const el = document.getElementById(`step-${s.key}`);
    if (!el) return;
    el.className = 'progress-step' + (i < currentIdx ? ' done' : i === currentIdx ? ' active' : '');
  });
}

async function processVideo() {
  const ytUrl = document.getElementById("ytUrl").value;
  const fileInput = document.getElementById("fileInput");
  const status = document.getElementById("status");
  const button = document.querySelector('button[onclick="processVideo()"]');

  if (!ytUrl && fileInput.files.length === 0) {
    status.innerHTML = '<span style="color: var(--error)">⚠️ Please enter a YouTube URL or upload a file</span>';
    return;
  }

  const isUpload = fileInput.files.length > 0;
  button.disabled = true;
  button.innerHTML = '<div class="loading"></div> Processing...';
  status.innerHTML = '';
  initProgressUI(isUpload);
  updateProgress('init', 0, 'Initializing...');

  try {
    let response;
    if (isUpload) {
      const formData = new FormData();
      formData.append('file', fileInput.files[0]);
      response = await fetch(`${API_BASE_URL}/process`, { method: "POST", body: formData });
    } else {
      response = await fetch(`${API_BASE_URL}/process`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url: ytUrl })
      });
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";

    while (true) {
      const { value, done } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      let lines = buffer.split("\n");
      buffer = lines.pop();

      for (let line of lines) {
        const clean = line.trim();
        if (!clean || !clean.startsWith("data: ")) continue;
        const content = clean.slice(6).trim();

        if (content.startsWith("COMPLETED:")) {
          try {
            const finalData = JSON.parse(content.slice(10));
            updateProgress('complete', 100, '✅ Done! Redirecting...');
            localStorage.setItem("currentTranscript", finalData.transcript);
            localStorage.setItem("currentSummary", finalData.summary);
            localStorage.setItem("pdfUrl", finalData.pdf_url);
            localStorage.setItem("videoFolder", finalData.video_folder);
            setTimeout(() => { window.location.href = "qa.html"; }, 800);
          } catch (e) { console.error("COMPLETED parse error", e); }
          return;
        }

        try {
          const update = JSON.parse(content);
          if (update.error) throw new Error(update.error);
          if (update.percentage !== undefined) {
            updateProgress(update.step, update.percentage, update.status);
          }
        } catch (e) {
          if (e.message && !e.message.includes('JSON')) throw e;
        }
      }
    }
  } catch (err) {
    console.error(err);
    status.innerHTML = `<span style="color: var(--error)">❌ Error: ${err.message}</span>`;
    button.disabled = false;
    button.innerHTML = '<span>🚀 Process Video</span>';
  }
}

window.processVideo = processVideo;
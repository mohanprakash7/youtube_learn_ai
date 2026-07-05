import { API_BASE_URL } from './config.js';

const videoList = document.getElementById("videoList");

function getVideoIdFromFolder(folderName, sourceUrl) {
  if (sourceUrl) {
    const match = sourceUrl.match(/(?:youtube\.com\/(?:[^\/]+\/.+\/|(?:v|e(?:mbed)?)\/|.*[?&]v=)|youtu\.be\/)([^"&?\/\s]{11})/);
    if (match) return match[1];
  }
  if (folderName.startsWith("yt_")) {
    return folderName.slice(3);
  }
  return null;
}

function getThumbnailUrl(videoId) {
  return videoId ? `https://img.youtube.com/vi/${videoId}/mqdefault.jpg` : null;
}

async function loadVideos() {
  videoList.innerHTML = '<div class="loading" style="grid-column: 1 / -1; text-align: center; padding: 3rem;"></div>';

  try {
    const response = await fetch(`${API_BASE_URL}/list_videos`);
    const data = await response.json();

    if (data.error) {
      videoList.innerHTML = `<p style="color: var(--error); grid-column: 1 / -1; text-align: center;">Error: ${data.error}</p>`;
      return;
    }

    if (!data.videos || data.videos.length === 0) {
      videoList.innerHTML = '<p style="color: var(--text-muted); grid-column: 1 / -1; text-align: center;">No videos processed yet. <a href="index.html" class="link">Process your first video →</a></p>';
      return;
    }

    videoList.innerHTML = '';

    data.videos.forEach(video => {
      const details = video.id;
      const card = document.createElement("div");
      card.className = "video-card";

      const videoId = getVideoIdFromFolder(video.id, null);
      const thumbUrl = getThumbnailUrl(videoId);

      const sourceLabel = video.source_type === 'youtube' ? 'YouTube' : 'Upload';
      const statusBadge = video.status === 'completed'
        ? '<span class="badge" style="background: var(--success);">Completed</span>'
        : '<span class="badge" style="background: var(--warning);">Processing</span>';

      card.innerHTML = `
        ${thumbUrl ? `<img class="video-card-thumb" src="${thumbUrl}" alt="${video.title}" loading="lazy">` : ''}
        <h3>${video.title}</h3>
        <p>${video.summary}</p>
        <div class="video-card-meta">
          <span>${sourceLabel}</span>
          ${statusBadge}
          <span>${new Date(video.created * 1000).toLocaleDateString()}</span>
        </div>
      `;
      card.onclick = () => loadVideoDetails(video.id);
      videoList.appendChild(card);
    });
  } catch (err) {
    console.error("Failed to load videos:", err);
    videoList.innerHTML = '<p style="color: var(--error); grid-column: 1 / -1; text-align: center;">Failed to connect to server</p>';
  }
}

async function loadVideoDetails(videoId) {
  try {
    const response = await fetch(`${API_BASE_URL}/get_video/${videoId}`);
    const data = await response.json();

    if (data.error) {
      alert(`Error: ${data.error}`);
      return;
    }

    localStorage.setItem("currentTranscript", data.transcript);
    localStorage.setItem("currentSummary", data.summary);
    localStorage.setItem("pdfUrl", data.pdf_url);
    localStorage.setItem("videoFolder", data.video_folder);

    window.location.href = "qa.html";
  } catch (err) {
    console.error("Failed to load video details:", err);
    alert("Failed to load video details");
  }
}

loadVideos();

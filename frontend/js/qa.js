import { API_BASE_URL } from './config.js';

let youtubePlayer = null;

// YouTube API ready callback
window.onYouTubeIframeAPIReady = function() {
    console.log('YouTube API ready');
};

function extractVideoId(url) {
    if (!url) return null;
    const regex = /(?:youtube\.com\/(?:[^\/]+\/.+\/|(?:v|e(?:mbed)?)\/|.*[?&]v=)|youtu\.be\/)([^"&?\/\s]{11})/;
    const match = url.match(regex);
    return match ? match[1] : null;
}

function loadYouTubePlayer(videoId) {
    const playerDiv = document.getElementById('videoPlayer');
    
    if (!videoId) {
        playerDiv.innerHTML = '<div class="video-placeholder">No YouTube video available</div>';
        return;
    }

    playerDiv.innerHTML = '<div id="youtubePlayer"></div>';
    
    youtubePlayer = new YT.Player('youtubePlayer', {
        videoId: videoId,
        width: '100%',
        height: '100%',
        playerVars: {
            autoplay: 0,
            controls: 1,
            modestbranding: 1,
            rel: 0
        }
    });
}

async function loadVideoData() {
    const videoFolder = localStorage.getItem("videoFolder");
    if (!videoFolder) return;

    try {
        const folderId = videoFolder.split(/[\\\/]/).pop();
        const response = await fetch(`${API_BASE_URL}/get_video/${folderId}`);
        const data = await response.json();
        
        if (data.metadata && data.metadata.source_url) {
            const videoId = extractVideoId(data.metadata.source_url);
            if (videoId) {
                // Wait for YouTube API to be ready
                if (typeof YT !== 'undefined' && YT.Player) {
                    loadYouTubePlayer(videoId);
                } else {
                    // Wait for API to load
                    window.onYouTubeIframeAPIReady = function() {
                        loadYouTubePlayer(videoId);
                    };
                }
            }
        }
    } catch (error) {
        console.error('Error loading video data:', error);
        document.getElementById('videoPlayer').innerHTML = '<div class="video-placeholder">Error loading video</div>';
    }
}

// On page load, populate the dashboard panels
document.addEventListener("DOMContentLoaded", () => {
    const summary = localStorage.getItem("currentSummary");
    const transcript = localStorage.getItem("currentTranscript");
    
    const summaryDiv = document.getElementById("summaryDiv");
    const transcriptDiv = document.getElementById("transcriptDiv");

    if (summary && summaryDiv) {
        summaryDiv.innerHTML = summary.replace(/\n/g, '<br>');
    } else if (summaryDiv) {
        summaryDiv.innerHTML = '<span style="color: var(--text-muted)">No summary available. Please process a video first.</span>';
    }

    if (transcript && transcriptDiv) {
        transcriptDiv.innerHTML = transcript.replace(/\n/g, '<br>');
    } else if (transcriptDiv) {
        transcriptDiv.innerHTML = '<span style="color: var(--text-muted)">No transcript available. Please process a video first.</span>';
    }

    // Load video player
    loadVideoData();
});

async function ask() {
    const questionInput = document.getElementById("questionInput");
    const chatBox = document.getElementById("chatBox");
    const sendButton = document.querySelector('.input-group button');
    const question = questionInput.value.trim();
    
    const transcript = localStorage.getItem("currentTranscript");
    const videoFolder = localStorage.getItem("videoFolder");

    if (!question) return;
    if (!transcript) {
        chatBox.innerHTML += `<div class="ai-msg" style="border-color: var(--error);"><strong>Error:</strong><br>No context found. Please process a video first.</div>`;
        chatBox.scrollTop = chatBox.scrollHeight;
        return;
    }

    // Add user message to UI
    chatBox.innerHTML += `<div class="user-msg"><strong>You:</strong><br>${question}</div>`;
    questionInput.value = "";
    chatBox.scrollTop = chatBox.scrollHeight;

    // Show loading state
    const loadingMsg = document.createElement('div');
    loadingMsg.className = 'ai-msg';
    loadingMsg.innerHTML = '<div class="loading"></div> Thinking...';
    chatBox.appendChild(loadingMsg);
    chatBox.scrollTop = chatBox.scrollHeight;

    sendButton.disabled = true;

    try {
        const res = await fetch(`${API_BASE_URL}/ask`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ 
                question: question, 
                transcript: transcript,
                video_folder: videoFolder // Critical for embedding lookup
            })
        });

        const data = await res.json();
        if (data.error) throw new Error(data.error);

        // Remove loading message
        chatBox.removeChild(loadingMsg);

        // Add AI response to UI
        chatBox.innerHTML += `<div class="ai-msg"><strong>AI:</strong><br>${data.answer.replace(/\n/g, '<br>')}</div>`;
        chatBox.scrollTop = chatBox.scrollHeight;

    } catch (err) {
        chatBox.removeChild(loadingMsg);
        chatBox.innerHTML += `<div class="ai-msg" style="border-color: var(--error);"><strong>Error:</strong><br>${err.message}</div>`;
        chatBox.scrollTop = chatBox.scrollHeight;
    } finally {
        sendButton.disabled = false;
    }
}

function downloadPDF() {
    const pdfUrl = localStorage.getItem("pdfUrl");
    const videoFolder = localStorage.getItem("videoFolder");

    // Use the chat-inclusive endpoint when we have a folder reference
    if (videoFolder) {
        const folderId = videoFolder.split(/[\\/]/).pop();
        const fullUrl = `${API_BASE_URL}/download_pdf_with_chat/${folderId}`;
        const hiddenAnchor = document.getElementById("silentDownload");
        hiddenAnchor.href = fullUrl;
        hiddenAnchor.setAttribute("download", "Video_AI_Report.pdf");
        hiddenAnchor.click();
    } else if (pdfUrl) {
        const hiddenAnchor = document.getElementById("silentDownload");
        hiddenAnchor.href = `${API_BASE_URL}${pdfUrl}`;
        hiddenAnchor.setAttribute("download", "Video_AI_Report.pdf");
        hiddenAnchor.click();
    } else {
        alert("PDF report not found. Please process a video first.");
    }
}

window.ask = ask;
window.downloadPDF = downloadPDF;
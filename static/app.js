const form = document.querySelector("#add-form");
const urlInput = document.querySelector("#url");
const titleInput = document.querySelector("#title");
const kindInput = document.querySelector("#kind");
const message = document.querySelector("#message");
const list = document.querySelector("#video-list");
const count = document.querySelector("#count");
const search = document.querySelector("#search");
let videos = [];
let activeFilter = "All";

async function request(path, options = {}) {
  const response = await fetch(path, {
    headers: {"Content-Type": "application/json"},
    ...options
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "কাজটি সম্পন্ন করা যায়নি।");
  return data;
}

function escapeHTML(value) {
  return String(value).replace(/[&<>"']/g, char => ({
    "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;"
  })[char]);
}

function render() {
  const term = search.value.trim().toLowerCase();
  const filtered = videos.filter(video => {
    const matchesPlatform = activeFilter === "All" ||
      (activeFilter === "Other"
        ? !["YouTube","Facebook","Instagram","TikTok"].includes(video.platform)
        : video.platform === activeFilter);
    const matchesSearch = `${video.title} ${video.platform} ${video.kind} ${video.url}`.toLowerCase().includes(term);
    return matchesPlatform && matchesSearch;
  });
  count.textContent = videos.length;
  if (!filtered.length) {
    list.innerHTML = `<div class="empty"><div class="empty-icon">▧</div><h3>${videos.length ? "কোনো ফলাফল পাওয়া যায়নি" : "এখনো কোনো লিংক নেই"}</h3><p>${videos.length ? "অন্য শব্দ দিয়ে খুঁজে দেখো।" : "উপরের বক্সে প্রথম ভিডিও লিংকটি যোগ করো।"}</p></div>`;
    return;
  }
  list.innerHTML = filtered.map(video => `
    <article class="video-card">
      <div class="card-top"><span class="platform">${escapeHTML(video.platform)}</span><span class="kind">${escapeHTML(video.kind)}</span></div>
      <h3>${escapeHTML(video.title)}</h3>
      <div class="video-url" title="${escapeHTML(video.url)}">${escapeHTML(video.url)}</div>
      <div class="card-actions">
        <a class="open-link" href="${escapeHTML(video.url)}" target="_blank" rel="noopener noreferrer">মূল লিংক খুলুন ↗</a>
        <button class="delete-link" data-delete="${video.id}">মুছুন</button>
      </div>
    </article>`).join("");
}

async function loadVideos() {
  videos = await request("/api/videos");
  render();
}

form.addEventListener("submit", async event => {
  event.preventDefault();
  message.textContent = "";
  try {
    await request("/api/videos", {
      method: "POST",
      body: JSON.stringify({url: urlInput.value, title: titleInput.value, kind: kindInput.value})
    });
    form.reset();
    message.style.color = "#68e3ae";
    message.textContent = "লিংকটি সংরক্ষণ হয়েছে।";
    await loadVideos();
  } catch (error) {
    message.style.color = "#ff9aab";
    message.textContent = error.message;
  }
});

list.addEventListener("click", async event => {
  const button = event.target.closest("[data-delete]");
  if (!button) return;
  try {
    await request(`/api/videos/${button.dataset.delete}`, {method: "DELETE"});
    await loadVideos();
  } catch (error) {
    message.textContent = error.message;
  }
});

document.querySelector("#filters").addEventListener("click", event => {
  const button = event.target.closest("[data-filter]");
  if (!button) return;
  activeFilter = button.dataset.filter;
  document.querySelectorAll(".filter").forEach(item => item.classList.toggle("active", item === button));
  render();
});
search.addEventListener("input", render);

loadVideos().catch(error => {
  list.innerHTML = `<div class="empty"><h3>সার্ভারের সঙ্গে সংযোগ হচ্ছে না</h3><p>${escapeHTML(error.message)}</p></div>`;
});

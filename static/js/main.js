// PhotoShare — Main JS

// Live search
const navSearch = document.getElementById('navSearch');
const searchDropdown = document.getElementById('searchDropdown');

if (navSearch) {
  let timer;
  navSearch.addEventListener('input', e => {
    clearTimeout(timer);
    const q = e.target.value.trim();
    if (q.length < 2) { searchDropdown.classList.remove('show'); return; }
    timer = setTimeout(() => fetchSearch(q), 300);
  });

  document.addEventListener('click', e => {
    if (!navSearch.contains(e.target)) searchDropdown.classList.remove('show');
  });
}

async function fetchSearch(q) {
  try {
    const res = await fetch(`/api/search/?q=${encodeURIComponent(q)}`);
    const data = await res.json();
    renderSearchResults(data.results);
  } catch (e) { console.error(e); }
}

function renderSearchResults(results) {
  if (!results.length) {
    searchDropdown.innerHTML = '<div style="padding:16px;text-align:center;color:#5a5a72;font-size:13px">No results found</div>';
    searchDropdown.classList.add('show');
    return;
  }
  searchDropdown.innerHTML = results.map(r => `
    <a href="${r.url}" class="search-result-item">
      <img src="${r.image_url || ''}" class="search-result-thumb" onerror="this.style.display='none'">
      <div class="search-result-info">
        <div class="title">${r.title}</div>
        <div class="meta">by ${r.creator}${r.location ? ' · ' + r.location : ''}</div>
      </div>
    </a>
  `).join('');
  searchDropdown.classList.add('show');
}

// Star rating
document.querySelectorAll('.star-btn').forEach(btn => {
  btn.addEventListener('mouseenter', e => {
    const val = +btn.dataset.value;
    document.querySelectorAll('.star-btn').forEach(s => {
      s.classList.toggle('filled', +s.dataset.value <= val);
    });
  });
  btn.addEventListener('click', async e => {
    const val = +btn.dataset.value;
    const photoId = btn.closest('[data-photo-id]').dataset.photoId;
    try {
      const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]')?.value;
      const res = await fetch(`/photo/${photoId}/rate/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded', 'X-CSRFToken': csrfToken },
        body: `value=${val}`
      });
      const data = await res.json();
      if (data.success) {
        const ratingDisplay = document.getElementById('currentRating');
        if (ratingDisplay) ratingDisplay.textContent = data.avg;
        document.querySelectorAll('.star-btn').forEach(s => {
          s.classList.toggle('filled', +s.dataset.value <= val);
        });
        showToast('Rating saved!', 'success');
      }
    } catch (e) { showToast('Failed to rate', 'error'); }
  });
});

// Reset stars on mouse leave
const starsWrap = document.querySelector('.stars-input');
if (starsWrap) {
  const userRating = +starsWrap.dataset.userRating || 0;
  starsWrap.addEventListener('mouseleave', () => {
    document.querySelectorAll('.star-btn').forEach(s => {
      s.classList.toggle('filled', +s.dataset.value <= userRating);
    });
  });
}

// Upload preview
const fileInput = document.querySelector('.file-input');
const uploadPreview = document.querySelector('.upload-preview');
const uploadZone = document.querySelector('.upload-zone');

if (fileInput && uploadZone) {
  uploadZone.addEventListener('click', () => fileInput.click());

  ['dragenter','dragover'].forEach(ev => {
    uploadZone.addEventListener(ev, e => { e.preventDefault(); uploadZone.classList.add('dragover'); });
  });
  ['dragleave','drop'].forEach(ev => {
    uploadZone.addEventListener(ev, e => { e.preventDefault(); uploadZone.classList.remove('dragover'); });
  });
  uploadZone.addEventListener('drop', e => {
    const file = e.dataTransfer.files[0];
    if (file && file.type.startsWith('image/')) {
      fileInput.files = e.dataTransfer.files;
      showPreview(file);
    }
  });

  fileInput.addEventListener('change', e => {
    if (e.target.files[0]) showPreview(e.target.files[0]);
  });
}

function showPreview(file) {
  if (!uploadPreview) return;
  const reader = new FileReader();
  reader.onload = e => {
    uploadPreview.src = e.target.result;
    uploadPreview.style.display = 'block';
  };
  reader.readAsDataURL(file);
}

// Toast notifications
function showToast(msg, type = 'success') {
  const wrap = document.querySelector('.messages-wrap') || (() => {
    const d = document.createElement('div');
    d.className = 'messages-wrap';
    document.body.appendChild(d);
    return d;
  })();
  const toast = document.createElement('div');
  toast.className = `alert alert-${type}`;
  toast.innerHTML = `${msg} <button class="alert-close" onclick="this.parentElement.remove()">×</button>`;
  wrap.appendChild(toast);
  setTimeout(() => toast.remove(), 4000);
}

// Auto-dismiss alerts
setTimeout(() => {
  document.querySelectorAll('.alert').forEach(a => a.remove());
}, 5000);

// Confirm delete
document.querySelectorAll('[data-confirm]').forEach(btn => {
  btn.addEventListener('click', e => {
    if (!confirm(btn.dataset.confirm)) e.preventDefault();
  });
});

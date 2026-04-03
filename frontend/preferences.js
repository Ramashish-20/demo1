// Style selection
function selectStyle(element) {
    document.querySelectorAll('.style-card').forEach(card => card.classList.remove('active'));
    element.classList.add('active');
    document.getElementById('selectedStyle').value = element.innerText.trim();
}

// Image Preview
function previewImage(input) {
    const file = input.files[0];
    if (file) {
        const reader = new FileReader();
        reader.onload = (e) => document.getElementById('preview').src = e.target.result;
        reader.readAsDataURL(file);
    }
}

async function generateDesign() {
    const style = document.getElementById('selectedStyle').value;
    const roomType = document.getElementById('roomType').value;
    const budget = document.getElementById('budget').value;
    const email = localStorage.getItem('userEmail') || 'guest@example.com';

    const btn = document.getElementById('genBtn');
    const spinner = document.getElementById('spinner');
    const resultArea = document.getElementById('ai-result');
    const imgElement = document.getElementById('designed-image');
    const suggestionEl = document.getElementById('suggestion-text');

    if (!style) {
        alert('Please select a style!');
        return;
    }

    btn.disabled = true;
    btn.innerText = '🎨 AI is Designing...';
    spinner.style.display = 'block';
    resultArea.style.display = 'none';

    const base = window.API_BASE || 'http://127.0.0.1:5000';

    try {
        const response = await fetch(base + '/api/recommend', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                email,
                style,
                roomType,
                budget,
                furniture: [],
            }),
        });

        const data = await response.json();

        if (response.status === 403 && data.status === 'LimitReached') {
            alert(data.message || "You've reached your plan limit.");
            spinner.style.display = 'none';
            btn.disabled = false;
            btn.innerText = 'Generate My Design';
            return;
        }

        if (!response.ok || data.status !== 'Success') {
            alert(data.error || data.message || 'Generation failed. Is the backend running?');
            spinner.style.display = 'none';
            btn.disabled = false;
            btn.innerText = 'Generate My Design';
            return;
        }

        const imageUrl = data.designed_image;
        if (!imageUrl) {
            alert('No image URL returned.');
            spinner.style.display = 'none';
            btn.disabled = false;
            btn.innerText = 'Generate My Design';
            return;
        }

        suggestionEl.textContent = '';
        const geminiNote = document.createElement('span');
        geminiNote.style.cssText =
            'display:inline-block;font-size:12px;background:#e8f0e4;color:#4a5c38;padding:4px 10px;border-radius:999px;margin-bottom:10px;';
        geminiNote.textContent = data.gemini_enhanced
            ? '✨ Tips & prompt enhanced with Google Gemini'
            : 'Design preview';
        suggestionEl.appendChild(geminiNote);
        suggestionEl.appendChild(document.createElement('br'));
        suggestionEl.appendChild(document.createTextNode(data.ai_suggestion || ''));

        imgElement.referrerPolicy = 'no-referrer';
        imgElement.onload = function () {
            spinner.style.display = 'none';
            resultArea.style.display = 'block';
            btn.disabled = false;
            btn.innerText = 'Generate My Design';
            resultArea.scrollIntoView({ behavior: 'smooth' });
        };
        imgElement.onerror = function () {
            spinner.style.display = 'none';
            btn.disabled = false;
            btn.innerText = 'Generate My Design';
            alert('Image failed to load. Check your network or try again.');
        };
        imgElement.src = imageUrl;
    } catch (err) {
        console.error(err);
        alert('Server error — make sure the Flask backend is running.');
        spinner.style.display = 'none';
        btn.disabled = false;
        btn.innerText = 'Generate My Design';
    }
}

window.onload = () => {
    document.getElementById('user-name-display').innerText = localStorage.getItem('username') || 'Guest';
};

function logout() {
    localStorage.clear();
    window.location.href = 'login.html';
}

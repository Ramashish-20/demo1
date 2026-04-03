// Style selection
function selectStyle(element) {
    document.querySelectorAll('.style-card').forEach(card => card.classList.remove('active'));
    element.classList.add('active');
    document.getElementById('selectedStyle').value = element.innerText;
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

// MAIN GENERATION LOGIC
async function generateDesign() {
    const style = document.getElementById('selectedStyle').value;
    const roomType = document.getElementById('roomType').value;
    const budget = document.getElementById('budget').value;
    const email = localStorage.getItem('userEmail') || "guest@example.com";
    
    const btn = document.getElementById('genBtn');
    const spinner = document.getElementById('spinner');
    const resultArea = document.getElementById('ai-result');
    const imgElement = document.getElementById('designed-image');

    if (!style) { alert("Please select a style!"); return; }

    btn.disabled = true;
    btn.innerText = "🎨 AI is Designing...";
    spinner.style.display = "block";
    resultArea.style.display = "none";

    try {
        const response = await fetch('http://127.0.0.1:5000/api/recommend', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, style, roomType, budget })
        });

        const data = await response.json();
        const cleanPrompt = encodeURIComponent(`${style} ${roomType} interior design professional`);

        // --- EXPERIMENTAL MULTI-SOURCE LOGIC ---
        let attempts = 0;
        const urls = [
            `https://image.pollinations.ai/prompt/${cleanPrompt}?nologo=true&seed=${Math.random()}`,
            `https://source.unsplash.com/featured/?interior,${roomType},${style}`, // Fallback 1: Unsplash
            `https://loremflickr.com/1024/1024/${roomType},${style}/all` // Fallback 2: Flickr
        ];

        function tryLoadImage(urlIndex) {
            if (urlIndex >= urls.length) {
                // Agar sab fail ho jaye
                spinner.style.display = "none";
                btn.disabled = false;
                btn.innerText = "Try Again";
                alert("AI Servers are heavy. Please check internet and try again.");
                return;
            }

            console.log("Trying Source:", urlIndex + 1);
            imgElement.src = urls[urlIndex];

            imgElement.onload = function() {
                spinner.style.display = "none";
                resultArea.style.display = "block";
                btn.disabled = false;
                btn.innerText = "Generate My Design";
                document.getElementById('suggestion-text').innerText = data.ai_suggestion;
                resultArea.scrollIntoView({ behavior: 'smooth' });
            };

            imgElement.onerror = function() {
                console.warn(`Source ${urlIndex + 1} failed. Trying next...`);
                tryLoadImage(urlIndex + 1);
            };
        }

        tryLoadImage(0);

    } catch (err) {
        alert("Server Error! Make sure app.py is running.");
        btn.disabled = false;
        spinner.style.display = "none";
    }
}

// Auth & Logout
window.onload = () => {
    document.getElementById('user-name-display').innerText = localStorage.getItem('username') || "Guest";
};

function logout() {
    localStorage.clear();
    window.location.href = 'login.html';
}
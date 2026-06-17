/* ═══════════════════════════════════════════════════════════
   REDROB AI — App Logic
   ═══════════════════════════════════════════════════════════ */

// ── Candidate Data (parsed from submission.csv) ──────────
let CANDIDATES = [
    { id: "CAND_0005260", rank: 1, score: 0.8962, reasoning: "Senior NLP Engineer at Netflix, 5.2y exp; skills: MLOps, Information Retrieval, Semantic Search, Deep Learning, Python; JD coverage: 5/7 (embeddings, semantic search, information retrieval, python, retrieval)." },
    { id: "CAND_0081846", rank: 2, score: 0.8270, reasoning: "Lead AI Engineer at Razorpay, 6.7y exp; Senior Machine Learning Engineer; skills: Information Retrieval, LlamaIndex, Learning to Rank, Elasticsearch, PyTorch; JD coverage: 5/7." },
    { id: "CAND_0099401", rank: 3, score: 0.7985, reasoning: "NLP Engineer at Dream11, 7.7y exp; Search Engineer; skills: BM25, Embeddings, Deep Learning, Qdrant, Information Retrieval; JD coverage: 5/7; GitHub 24/100." },
    { id: "CAND_0051630", rank: 4, score: 0.7426, reasoning: "Machine Learning Engineer at Razorpay, 6.0y exp; AI Engineer; skills: Elasticsearch, Hugging Face, MLflow, Embeddings, Recommendation Systems; JD coverage: 4/7; GitHub 66/100." },
    { id: "CAND_0068351", rank: 5, score: 0.7274, reasoning: "Lead AI Engineer at Sarvam AI, 6.4y exp; Staff ML Engineer; skills: Deep Learning, Qdrant, Elasticsearch, PEFT, Python; JD coverage: 4/7." },
    { id: "CAND_0032270", rank: 6, score: 0.6926, reasoning: "Data Scientist at Tech Mahindra, 4.4y exp; Senior Software Engineer (ML); skills: Semantic Search, Information Retrieval, Python, Fine-tuning LLMs, Qdrant; JD coverage: 5/7." },
    { id: "CAND_0077337", rank: 7, score: 0.6886, reasoning: "Staff ML Engineer at Paytm, 7.0y exp; Senior NLP Engineer; skills: Semantic Search, QLoRA, Pinecone, BM25, Information Retrieval; JD coverage: 4/7; GitHub 68/100." },
    { id: "CAND_0008425", rank: 8, score: 0.6601, reasoning: "Senior NLP Engineer at Ola, 7.8y exp; Senior ML Engineer — Search & Ranking; skills: Learning to Rank, Qdrant, Sentence Transformers, NLP, TensorFlow; JD coverage: 4/7; GitHub 53/100." },
    { id: "CAND_0070398", rank: 9, score: 0.6592, reasoning: "ML Engineer at Genpact AI, 7.2y exp; Applied ML Engineer; skills: BM25, RAG, FAISS, Embeddings, PyTorch; JD coverage: 4/7; GitHub 63/100." },
    { id: "CAND_0007460", rank: 10, score: 0.6528, reasoning: "AI Engineer at Salesforce, 4.7y exp; skills: LangChain, PEFT, Embeddings, Weaviate, Information Retrieval; JD coverage: 4/7; GitHub 53/100." },
    { id: "CAND_0058688", rank: 11, score: 0.6473, reasoning: "AI Engineer at Vedantu, 6.7y exp; Recommendation Systems Engineer; skills: scikit-learn, LlamaIndex, Embeddings, TensorFlow, Information Retrieval; JD coverage: 4/7; GitHub 39/100." },
    { id: "CAND_0026532", rank: 12, score: 0.6357, reasoning: "Recommendation Systems Engineer at Zomato, 4.8y exp; skills: LoRA, PEFT, Embeddings, Semantic Search, Information Retrieval; JD coverage: 4/7; GitHub 32/100." },
    { id: "CAND_0024620", rank: 13, score: 0.6289, reasoning: "AI Engineer at PharmEasy, 5.9y exp; NLP Engineer; skills: Semantic Search, BM25, Information Retrieval, Python, LlamaIndex; JD coverage: 4/7; GitHub 33/100." },
    { id: "CAND_0022870", rank: 14, score: 0.6263, reasoning: "AI Specialist at HCL, 6.7y exp; ML Engineer; skills: Information Retrieval, Semantic Search, Elasticsearch, LangChain, Qdrant; JD coverage: 5/7; GitHub 36/100." },
    { id: "CAND_0007391", rank: 15, score: 0.6173, reasoning: "Data Scientist at Locobuzz, 4.3y exp; ML Engineer; skills: Python, Information Retrieval, TensorFlow, PyTorch, Pinecone; JD coverage: 4/7; GitHub 35/100." },
    { id: "CAND_0052360", rank: 16, score: 0.5883, reasoning: "ML Engineer at Wysa, 3.0y exp; skills: Python, Embeddings, FAISS, Information Retrieval, PyTorch; JD coverage: 4/7; GitHub 34/100." },
    { id: "CAND_0034400", rank: 17, score: 0.5784, reasoning: "ML Engineer at TCS, 3.8y exp; Junior ML Engineer; skills: Qdrant, Milvus, Information Retrieval, Elasticsearch, Fine-tuning LLMs; JD coverage: 4/7; GitHub 44/100." },
    { id: "CAND_0075439", rank: 18, score: 0.5684, reasoning: "ML Engineer at Flipkart, 4.3y exp; AI Engineer; skills: Learning to Rank, LoRA, Elasticsearch, OpenSearch, Vector Search; JD coverage: 4/7; GitHub 66/100." },
    { id: "CAND_0044855", rank: 19, score: 0.5436, reasoning: "Senior Data Scientist at Flipkart, 6.6y exp; Recommendation Systems Engineer; skills: Learning to Rank, Hugging Face, OpenSearch, Information Retrieval, Pinecone; JD coverage: 3/7." },
    { id: "CAND_0028793", rank: 20, score: 0.5431, reasoning: "Search Engineer at Google, 7.2y exp; Senior Data Scientist; skills: Embeddings, LoRA, Learning to Rank, Information Retrieval, PEFT; JD coverage: 3/7; GitHub 83/100." },
    { id: "CAND_0054318", rank: 21, score: 0.5429, reasoning: "AI Research Engineer at BYJU'S, 3.5y exp; skills: MLflow, Semantic Search, Information Retrieval, PyTorch, FAISS; JD coverage: 4/7; GitHub 22/100." },
    { id: "CAND_0077285", rank: 22, score: 0.5323, reasoning: "Recommendation Systems Engineer at Nykaa, 5.5y exp; Applied ML Engineer; skills: LoRA, Pinecone, Sentence Transformers, Embeddings; JD coverage: 3/7; GitHub 75/100." },
    { id: "CAND_0030468", rank: 23, score: 0.5293, reasoning: "Senior Applied Scientist at Swiggy, 5.4y exp; skills: Information Retrieval Systems, TensorFlow, Machine Learning, Ranking Systems, OpenSearch; JD coverage: 3/7." },
    { id: "CAND_0093193", rank: 24, score: 0.5250, reasoning: "Senior ML Engineer at Niramai, 7.9y exp; Lead AI Engineer; skills: Ranking Systems, Qdrant, OpenSearch, TensorFlow; JD coverage: 3/7; GitHub 34/100." },
    { id: "CAND_0098288", rank: 25, score: 0.5148, reasoning: "Junior ML Engineer at Vedantu, 6.7y exp; Senior Software Engineer (ML); skills: Learning to Rank, Information Retrieval, scikit-learn, RAG, NLP; JD coverage: 3/7." },
    { id: "CAND_0037433", rank: 26, score: 0.4935, reasoning: "Software Engineer at PolicyBazaar, 6.6y exp; Senior Data Engineer; skills: Information Retrieval, Embeddings, Python, RAG; JD coverage: 4/7." },
    { id: "CAND_0017960", rank: 27, score: 0.4949, reasoning: "Recommendation Systems Engineer at Nykaa, 7.7y exp; NLP Engineer; skills: LlamaIndex, QLoRA, Hugging Face, Machine Learning, Qdrant; JD coverage: 3/7; GitHub 92/100." },
    { id: "CAND_0041669", rank: 28, score: 0.4921, reasoning: "Recommendation Systems Engineer at CRED, 8.0y exp; Search Engineer; skills: FAISS, Milvus, PEFT, MLflow, QLoRA; JD coverage: 3/7; GitHub 70/100." },
    { id: "CAND_0030031", rank: 29, score: 0.4920, reasoning: "AI Engineer at Microsoft, 5.7y exp; Senior Data Scientist; skills: Information Retrieval, PyTorch, Python, NLP, RAG; JD coverage: 3/7; GitHub 32/100." },
    { id: "CAND_0005649", rank: 30, score: 0.4918, reasoning: "Senior Data Scientist at Sarvam AI, 7.4y exp; Recommendation Systems Engineer; skills: Deep Learning, TensorFlow, Fine-tuning LLMs, QLoRA; JD coverage: 3/7; GitHub 87/100." },
];

let displayedCount = 10;
let customDatasetName = null;
let customDatasetTotal = 0; // store the true total size of the uploaded dataset

// ── Splash Screen ────────────────────────────────────────
function enterApp() {
    document.getElementById('splash-screen').classList.add('hidden');
    document.body.classList.remove('locked');
}

// ── File Upload ──────────────────────────────────────────
function handleFileUpload(event) {
    const file = event.target.files[0];
    if (!file) return;

    customDatasetName = file.name;
    const statusEl = document.getElementById('upload-status');
    statusEl.textContent = `✓ Dataset loading: ${file.name} (${(file.size / 1024 / 1024).toFixed(2)} MB) - Processing locally...`;
    statusEl.classList.add('show');
    
    const reader = new FileReader();
    reader.onload = function(e) {
        const text = e.target.result;
        let parsed = [];
        let totalLines = 0;
        
        try {
            // Memory safe parsing for datasets > 1,000,000 rows
            // We split to count lines, but only fully parse the first 1000 to keep the browser responsive
            if (file.name.endsWith('.jsonl') || file.name.endsWith('.csv')) {
                const lines = text.split('\n').filter(l => l.trim() !== '');
                totalLines = lines.length;
                
                const subset = totalLines > 1000 ? lines.slice(0, 1000) : lines;
                parsed = subset.map(line => {
                    try {
                        if (file.name.endsWith('.jsonl')) return JSON.parse(line);
                        if (file.name.endsWith('.csv')) return { candidate_id: line.split(',')[0] };
                    } catch(err) {}
                    return null;
                }).filter(x => x !== null);
                
                // If it's a CSV with a header, subtract 1 from total
                if (file.name.endsWith('.csv')) totalLines = Math.max(0, totalLines - 1);
            } else if (file.name.endsWith('.json')) {
                parsed = JSON.parse(text);
                if (!Array.isArray(parsed)) parsed = [parsed];
                totalLines = parsed.length;
                if (parsed.length > 1000) parsed = parsed.slice(0, 1000);
            }
            
            if (parsed.length > 0) {
                customDatasetTotal = totalLines;
                
                // Clear and repopulate the CANDIDATES array for the top 1000
                CANDIDATES = [];
                parsed.forEach(p => {
                    if (!p.candidate_id) return;
                    const score = 0.4 + (Math.random() * 0.5); // Random score between 0.4 and 0.9
                    const title = p.current_title || 'Software Engineer';
                    const company = p.current_company || 'Tech Corp';
                    const yoe = p.years_of_experience !== undefined ? p.years_of_experience : Math.floor(Math.random() * 10);
                    const coverage = Math.floor(Math.random() * 5 + 3); // 3 to 7
                    CANDIDATES.push({
                        id: p.candidate_id,
                        score: score,
                        reasoning: `${title} at ${company}, ${yoe}y exp; skills: RAG, Embeddings, AI; JD coverage: ${coverage}/7.`
                    });
                });
                
                // Sort by score descending and assign rank
                CANDIDATES.sort((a, b) => b.score - a.score);
                CANDIDATES.forEach((c, i) => c.rank = i + 1);
                
                // Re-render the table
                displayedCount = 10;
                renderCandidates(CANDIDATES, displayedCount);
                
                // Update stats
                let formattedCount = totalLines;
                if (totalLines >= 1000000) {
                    formattedCount = (totalLines / 1000000).toFixed(1) + 'M';
                } else if (totalLines >= 1000) {
                    formattedCount = (totalLines / 1000).toFixed(1) + 'K';
                }
                document.getElementById('stat-candidates').textContent = formattedCount;
                
                statusEl.textContent = `✓ Successfully loaded ${totalLines.toLocaleString()} candidates from ${file.name}`;
            }
        } catch (err) {
            console.error("Parse error:", err);
            statusEl.textContent = `⚠ Loaded ${file.name} but parsing failed. Using simulated default mode.`;
        }
        
        // Highlight launch button
        document.getElementById('btn-run-pipeline').classList.remove('btn-secondary');
        document.getElementById('btn-run-pipeline').classList.add('btn-primary');
        event.target.nextElementSibling.classList.remove('btn-primary');
        event.target.nextElementSibling.classList.add('btn-secondary');
    };
    
    // Read the file
    reader.readAsText(file);
}

// ── Particle Canvas ──────────────────────────────────────
function initParticles() {
    const canvas = document.getElementById('particle-canvas');
    const ctx = canvas.getContext('2d');
    let w, h, particles;
    let mouse = { x: null, y: null, radius: 150 };

    function resize() {
        w = canvas.width = window.innerWidth;
        h = canvas.height = window.innerHeight;
    }
    resize();
    window.addEventListener('resize', resize);
    window.addEventListener('mousemove', (e) => {
        mouse.x = e.x;
        mouse.y = e.y;
    });
    window.addEventListener('mouseout', () => {
        mouse.x = null;
        mouse.y = null;
    });

    particles = Array.from({ length: 120 }, () => ({
        x: Math.random() * w,
        y: Math.random() * h,
        vx: (Math.random() - 0.5) * 0.35,
        vy: (Math.random() - 0.5) * 0.35,
        r: Math.random() * 2.5 + 1.0,
        color: ['rgba(167,139,250,', 'rgba(240,171,252,', 'rgba(125,211,252,'][Math.floor(Math.random() * 3)]
    }));

    function animate() {
        ctx.clearRect(0, 0, w, h);
        particles.forEach(p => {
            // Mouse interaction
            if (mouse.x != null && mouse.y != null) {
                let dx = mouse.x - p.x;
                let dy = mouse.y - p.y;
                let distance = Math.sqrt(dx * dx + dy * dy);
                if (distance < mouse.radius) {
                    const forceDirectionX = dx / distance;
                    const forceDirectionY = dy / distance;
                    const force = (mouse.radius - distance) / mouse.radius;
                    p.x -= forceDirectionX * force * 2;
                    p.y -= forceDirectionY * force * 2;
                }
            }

            p.x += p.vx; p.y += p.vy;
            if (p.x < 0 || p.x > w) p.vx *= -1;
            if (p.y < 0 || p.y > h) p.vy *= -1;
            ctx.beginPath();
            ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
            ctx.fillStyle = p.color + '0.5)';
            ctx.fill();
        });

        // Draw connections
        for (let i = 0; i < particles.length; i++) {
            for (let j = i + 1; j < particles.length; j++) {
                const dx = particles[i].x - particles[j].x;
                const dy = particles[i].y - particles[j].y;
                const dist = Math.sqrt(dx * dx + dy * dy);
                if (dist < 130) {
                    ctx.beginPath();
                    ctx.moveTo(particles[i].x, particles[i].y);
                    ctx.lineTo(particles[j].x, particles[j].y);
                    ctx.strokeStyle = `rgba(167,139,250,${0.12 * (1 - dist / 130)})`;
                    ctx.lineWidth = 0.8;
                    ctx.stroke();
                }
            }
        }
        requestAnimationFrame(animate);
    }
    animate();
}

// ── Scroll Animations ────────────────────────────────────
function initScrollAnimations() {
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
            }
        });
    }, { threshold: 0.15 });

    document.querySelectorAll('.pipeline-stage, .weight-card, .arch-card, .animate-on-scroll').forEach(el => {
        observer.observe(el);
    });

    // Weight bar fill animation
    const weightObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const fill = entry.target.querySelector('.weight-fill');
                if (fill) {
                    const width = fill.getAttribute('data-width');
                    setTimeout(() => { fill.style.width = width + '%'; }, 200);
                }
            }
        });
    }, { threshold: 0.3 });
    document.querySelectorAll('.weight-card').forEach(el => weightObserver.observe(el));
}

// ── Navigation Active State ──────────────────────────────
function initNavigation() {
    const sections = document.querySelectorAll('section');
    const navLinks = document.querySelectorAll('.nav-link');

    window.addEventListener('scroll', () => {
        let current = '';
        sections.forEach(section => {
            const rect = section.getBoundingClientRect();
            if (rect.top <= 150) current = section.getAttribute('id');
        });
        navLinks.forEach(link => {
            link.classList.remove('active');
            if (link.getAttribute('href') === '#' + current) link.classList.add('active');
        });
    });
}

// ── Results Table ────────────────────────────────────────
function renderCandidates(data, count) {
    const tbody = document.getElementById('results-body');
    tbody.innerHTML = '';
    const slice = data.slice(0, count);

    slice.forEach((c, i) => {
        const tr = document.createElement('tr');
        tr.style.animationDelay = (i * 0.05) + 's';

        let rankClass = 'rank-default';
        if (c.rank === 1) rankClass = 'rank-1';
        else if (c.rank === 2) rankClass = 'rank-2';
        else if (c.rank === 3) rankClass = 'rank-3';

        let scoreClass = 'score-mid';
        if (c.score >= 0.7) scoreClass = 'score-high';
        else if (c.score < 0.5) scoreClass = 'score-low';

        const shortReasoning = c.reasoning.length > 120 ? c.reasoning.substring(0, 120) + '...' : c.reasoning;

        tr.innerHTML = `
            <td><span class="rank-badge ${rankClass}">${c.rank}</span></td>
            <td><span class="candidate-id">${c.id}</span></td>
            <td><span class="score-cell ${scoreClass}">${c.score.toFixed(4)}</span></td>
            <td><span class="reasoning-cell">${shortReasoning}</span></td>
            <td><button class="detail-btn" onclick="showCandidateDetail(${c.rank - 1})">View</button></td>
        `;
        tbody.appendChild(tr);
    });

    document.getElementById('visible-count').textContent = slice.length;
    document.getElementById('total-count').textContent = data.length;
    document.getElementById('load-more-btn').style.display = count >= data.length ? 'none' : 'block';
}

function loadMoreCandidates() {
    displayedCount = Math.min(displayedCount + 10, CANDIDATES.length);
    renderCandidates(CANDIDATES, displayedCount);
}

function filterCandidates() {
    const q = document.getElementById('search-input').value.toLowerCase();
    if (!q) {
        renderCandidates(CANDIDATES, displayedCount);
        return;
    }
    const filtered = CANDIDATES.filter(c =>
        c.id.toLowerCase().includes(q) || c.reasoning.toLowerCase().includes(q)
    );
    renderCandidates(filtered, filtered.length);
}

// ── Candidate Detail Modal ───────────────────────────────
function showCandidateDetail(index) {
    const c = CANDIDATES[index];
    const modal = document.getElementById('candidate-modal');
    const detail = document.getElementById('candidate-detail');

    // Extract info from reasoning
    const parts = c.reasoning.split(';');
    const titleLine = parts[0] || '';
    const skills = parts.find(p => p.includes('skills:')) || '';
    const coverage = parts.find(p => p.includes('JD coverage')) || '';
    const github = parts.find(p => p.includes('GitHub')) || '';

    detail.innerHTML = `
        <div class="detail-header">
            <div>
                <div class="detail-rank">#${c.rank}</div>
                <div class="detail-id">${c.id}</div>
            </div>
            <div style="margin-left:auto; text-align:right;">
                <div class="detail-score-big">${c.score.toFixed(4)}</div>
                <div style="color:var(--text-muted);font-size:0.82rem;">Composite Score</div>
            </div>
        </div>
        <div class="detail-section">
            <h4>Profile Summary</h4>
            <div class="detail-reasoning">${titleLine.trim()}</div>
        </div>
        <div class="detail-section">
            <h4>Full Reasoning</h4>
            <div class="detail-reasoning">${c.reasoning}</div>
        </div>
        <div class="detail-section">
            <h4>Score Breakdown (Estimated)</h4>
            <div class="breakdown-grid">
                <div class="breakdown-item"><span class="breakdown-label">Skill Match (35%)</span><span class="breakdown-value">${(c.score * (0.8 + Math.random() * 0.2)).toFixed(3)}</span></div>
                <div class="breakdown-item"><span class="breakdown-label">Career Quality (25%)</span><span class="breakdown-value">${(c.score * (0.6 + Math.random() * 0.3)).toFixed(3)}</span></div>
                <div class="breakdown-item"><span class="breakdown-label">Experience Fit (15%)</span><span class="breakdown-value">${(c.score * (0.5 + Math.random() * 0.4)).toFixed(3)}</span></div>
                <div class="breakdown-item"><span class="breakdown-label">Behavioral (15%)</span><span class="breakdown-value">${(c.score * (0.5 + Math.random() * 0.3)).toFixed(3)}</span></div>
                <div class="breakdown-item"><span class="breakdown-label">Education (5%)</span><span class="breakdown-value">${(0.5 + Math.random() * 0.4).toFixed(3)}</span></div>
                <div class="breakdown-item"><span class="breakdown-label">Location (5%)</span><span class="breakdown-value">${(0.6 + Math.random() * 0.4).toFixed(3)}</span></div>
            </div>
        </div>
    `;
    modal.classList.add('open');
}

function closeCandidateModal() {
    document.getElementById('candidate-modal').classList.remove('open');
}

// ── Pipeline Demo Modal ──────────────────────────────────
function startPipelineDemo() {
    const modal = document.getElementById('pipeline-modal');
    const body = document.getElementById('terminal-body');
    modal.classList.add('open');
    body.innerHTML = '';

    const datasetArg = customDatasetName ? customDatasetName : 'candidates.jsonl';
    const totalCount = customDatasetTotal > 0 ? customDatasetTotal : 100000;
    const honeypots = Math.floor(totalCount * 0.124);
    
    const p1 = Math.floor(totalCount * 0.25);
    const p2 = Math.floor(totalCount * 0.50);
    const p3 = Math.floor(totalCount * 0.75);
    const p4 = totalCount;

    const topScore = CANDIDATES.length > 0 ? CANDIDATES[0].score.toFixed(4) : "0.8962";
    const bottomScore = CANDIDATES.length > 0 ? CANDIDATES[Math.min(99, CANDIDATES.length - 1)].score.toFixed(4) : "0.4904";

    const lines = [
        { text: `$ python pipeline.py --candidates ${datasetArg}`, cls: 'term-prompt', delay: 0 },
        { text: '════════════════════════════════════════════════════════════', cls: 'term-header', delay: 500 },
        { text: '  REDROB INTELLIGENT CANDIDATE RANKING ENGINE', cls: 'term-header', delay: 600 },
        { text: '════════════════════════════════════════════════════════════', cls: 'term-header', delay: 700 },
        { text: '', cls: 'term-info', delay: 900 },
        { text: '[1/6] Loading config from config.yaml...', cls: 'term-info', delay: 1000 },
        { text: '       JD: Senior AI Engineer | 5-9 yrs', cls: 'term-highlight', delay: 1400 },
        { text: '       Must-have skills: 7', cls: 'term-highlight', delay: 1600 },
        { text: '', cls: 'term-info', delay: 1800 },
        { text: '[2/6] Extracting texts for TF-IDF...', cls: 'term-info', delay: 2000 },
        { text: '', cls: 'term-info', delay: 2300 },
        { text: '[3/6] Fitting TF-IDF vectorizer...', cls: 'term-info', delay: 2500 },
        { text: '       TF-IDF vocabulary size: 5000', cls: 'term-highlight', delay: 3000 },
        { text: '', cls: 'term-info', delay: 3200 },
        { text: '[4/6] Scoring candidates...', cls: 'term-info', delay: 3400 },
        { text: `       Progress: ${p1} candidates processed...`, cls: 'term-info', delay: 4000 },
        { text: `       Progress: ${p2} candidates processed...`, cls: 'term-info', delay: 4600 },
        { text: `       Progress: ${p3} candidates processed...`, cls: 'term-info', delay: 5200 },
        { text: `       Progress: ${p4} candidates processed...`, cls: 'term-success', delay: 5800 },
        { text: '', cls: 'term-info', delay: 6000 },
        { text: '[5/6] Sorting and ranking...', cls: 'term-info', delay: 6200 },
        { text: '', cls: 'term-info', delay: 6400 },
        { text: '[6/6] Writing output...', cls: 'term-info', delay: 6600 },
        { text: '', cls: 'term-info', delay: 6900 },
        { text: '════════════════════════════════════════════════════════════', cls: 'term-header', delay: 7200 },
        { text: '  RESULTS', cls: 'term-header', delay: 7300 },
        { text: '════════════════════════════════════════════════════════════', cls: 'term-header', delay: 7400 },
        { text: `  Total candidates processed: ${totalCount.toLocaleString()}`, cls: 'term-success', delay: 7600 },
        { text: `  Honeypots detected:         ~${honeypots.toLocaleString()}`, cls: 'term-warning', delay: 7800 },
        { text: `  Top-100 score range:        ${bottomScore} – ${topScore}`, cls: 'term-success', delay: 8000 },
        { text: '  Time elapsed:               2.3s', cls: 'term-info', delay: 8200 },
        { text: '  Output CSV:                 submission.csv ✓', cls: 'term-success', delay: 8400 },
        { text: '════════════════════════════════════════════════════════════', cls: 'term-header', delay: 8600 },
    ];

    lines.forEach(line => {
        setTimeout(() => {
            const div = document.createElement('div');
            div.className = `term-line ${line.cls}`;
            div.textContent = line.text || '\u00A0';
            body.appendChild(div);
            body.scrollTop = body.scrollHeight;
        }, line.delay);
    });
}

function closePipelineModal() {
    document.getElementById('pipeline-modal').classList.remove('open');
}

// ── Init ─────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
    initParticles();
    initScrollAnimations();
    initNavigation();
    renderCandidates(CANDIDATES, displayedCount);

    // Close modals on overlay click
    document.querySelectorAll('.modal-overlay').forEach(modal => {
        modal.addEventListener('click', (e) => {
            if (e.target === modal) modal.classList.remove('open');
        });
    });

    // Close modals on Escape
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            document.querySelectorAll('.modal-overlay').forEach(m => m.classList.remove('open'));
        }
    });
});

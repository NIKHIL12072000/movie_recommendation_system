const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const icon = (name) => '<svg aria-hidden="true"><use href="#i-' + name + '"/></svg>';
let current = null, labData = null, tab = 'pipeline', mergeStep = 0, selectedToken = 0, modelStage = 0;
let labRequest = 0, searchRequest = 0, recognition = null, recording = false;

async function api(path, body) {
  const response = await fetch(path, body ? {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(body)} : {});
  if (!response.ok) throw new Error('Request failed (' + response.status + ')');
  return response.json();
}

function artwork(item, index) {
  const palettes = [
    ['#dca064','#783b32','#2c253b'], ['#a6b5de','#48557e','#22263d'],
    ['#e5a16b','#a2513e','#38283e'], ['#86c5c5','#3c757d','#203447'],
    ['#c3a5db','#6d578b','#2c2948'], ['#e1bd7a','#8c653c','#32283c']
  ];
  let seed = 0;
  for (const c of item.id) seed = (seed * 31 + c.charCodeAt(0)) >>> 0;
  const p = palettes[seed % palettes.length], id = 'art' + index;
  let scene = '';
  if (seed % 2) {
    for (let n=0;n<11;n++) {
      const h = 12 + ((seed >>> (n % 16)) + n * 13) % 31;
      const x = n * 9 - 3;
      scene += '<rect x="' + x + '" y="' + (78-h) + '" width="8" height="' + h + '" fill="' + p[2] + '"/>';
      if (h > 27) scene += '<path d="M' + (x+2) + ' ' + (82-h) + 'v5" stroke="' + p[0] + '" stroke-width="1" opacity=".5"/>';
    }
  } else {
    scene = '<path d="M0 67 18 43 31 59 48 36 71 62 90 45 90 100H0Z" fill="' + p[2] + '" opacity=".65"/>' +
      '<path d="M0 77 20 64 37 73 59 52 90 70V110H0Z" fill="' + p[2] + '"/>';
  }
  return '<div class="poster" style="--c1:' + p[1] + ';--c2:' + p[2] + '"><svg viewBox="0 0 90 110" preserveAspectRatio="xMidYMid slice" aria-hidden="true">' +
    '<defs><linearGradient id="' + id + '" x2="0" y2="1"><stop stop-color="' + p[1] + '"/><stop offset=".65" stop-color="' + p[0] + '"/><stop offset="1" stop-color="' + p[2] + '"/></linearGradient></defs>' +
    '<rect width="90" height="110" fill="url(#' + id + ')"/><circle cx="59" cy="30" r="16" fill="' + p[0] + '" opacity=".95"/>' +
    '<path d="M0 38h42m-35 4h24m25-23h30" stroke="' + p[0] + '" opacity=".35" stroke-width="1"/>' + scene +
    '<path d="M0 89q25-8 44 0t46-4v25H0z" fill="' + p[2] + '"/><path d="M0 99q22-6 44-1t46-5" fill="none" stroke="' + p[0] + '" opacity=".35"/></svg>' +
    '<span class="poster-index">' + String(index+1).padStart(2,'0') + '</span></div>';
}

function renderResults(data) {
  current = data;
  $('#resultCount').textContent = data.results.length + ' results';
  const intent = data.intent;
  const tags = [intent.type === 'Any' ? 'Movies & TV' : intent.type, ...(intent.genres || [])];
  tags.push(...(intent.language_names || []));
  if (intent.excluded_language_names?.length) tags.push('No ' + intent.excluded_language_names.join(', '));
  if (intent.tone && intent.tone !== 'Any') tags.push(intent.tone + ' tone');
  if (intent.min_year) tags.push(intent.min_year + '+');
  if (intent.exclude_genres.length) tags.push('No ' + intent.exclude_genres.join(', '));
  $('#resultContext').innerHTML = '<span>Interpreted as</span>' + tags.map(t => '<span class="tag">' + esc(t) + '</span>').join('');
  $('#catalogNote').innerHTML = 'Live catalog · ' + data.catalog_count +
    ' candidates from <a href="https://www.wikidata.org/" target="_blank" rel="noopener noreferrer">Wikidata</a>';
  $('#results').innerHTML = data.results.length ? data.results.map((r,i) =>
    '<article class="result-card">' + artwork(r,i) +
    '<div class="card-body"><div class="card-meta"><span>' + esc(r.type) + '</span><span>' + esc(r.year) + '</span></div>' +
    '<h3>' + esc(r.title) + '</h3><div class="card-genres">' + [...r.genres, ...(r.languages || [])].map(g => '<span class="tag">' + esc(g) + '</span>').join('') + '</div>' +
    '<p class="reason">' + esc(r.reason) + '</p></div>' +
    '<div class="card-side"><span class="score">' + Number(r.similarity).toFixed(2) + ' sim.</span>' +
    (r.imdb_id ? '<a class="imdb-link" href="https://www.imdb.com/title/' + esc(r.imdb_id) + '/" target="_blank" rel="noopener noreferrer">IMDb ' + icon('external') + '</a>' : '') +
    '<a class="imdb-link" href="' + esc(r.source_url) + '" target="_blank" rel="noopener noreferrer">Wikidata ' + icon('external') + '</a></div></article>'
  ).join('') : '<div class="empty">No catalog titles match these filters. Try a broader request.</div>';
}

async function refreshLab(text) {
  const ticket = ++labRequest;
  labData = null;
  mergeStep = 0; selectedToken = 0;
  if (tab !== 'pipeline' && tab !== 'vectors') renderLab();
  try {
    const data = await api('/api/lab', {text:text.slice(0,160)});
    if (ticket !== labRequest) return;
    labData = data;
    renderLab();
  } catch (e) {
    if (ticket === labRequest && tab !== 'pipeline' && tab !== 'vectors') {
      $('#labContent').innerHTML = '<div class="empty">The lab could not load. Submit a request to retry.</div>';
    }
  }
}

function pipeline() {
  const steps = [
    ['mic','#f3bc69','Speech to text','Browser speech recognition converts voice into editable text.'],
    ['layers','#d2a0dc','Python + FastAPI',current.mode === 'Omnix agent' ? 'The API receives text. The Omnix agent extracts viewing preferences.' : 'The API receives text and interprets viewing preferences.'],
    ['grid','#77c8cf','Fetch Wikidata','A live query retrieves movie and TV metadata. Recent queries are cached for five minutes.'],
    ['text','#b5a1ff','Tokenise & embed','The encoder turns text into tokens and a 384-dimensional vector.'],
    ['search','#77c8cf','Semantic search','Compare the request with catalog vectors and apply filters.'],
    ['film','#69d4aa','Rank recommendations','Return the closest catalog titles with their metadata.']
  ];
  return '<div class="lab-label">Current request</div><div class="query-preview">“' + esc(current.query) + '”</div>' +
    '<div class="flow">' + steps.map(s => '<div class="flow-step"><div class="flow-icon" style="--tone:' + s[1] + '">' + icon(s[0]) +
      '</div><div><h3>' + s[2] + '</h3><p>' + s[3] + '</p></div></div>').join('') + '</div>';
}

function vectors() {
  const vals = current.vector;
  const cells = vals.map((v,i) => {
    const strength = Math.min(Math.abs(v) * 6, 1);
    const color = v < 0 ? '112,94,216' : '241,174,82';
    return '<span class="vector-cell" title="Dimension ' + i + ': ' + v + '" style="background:rgba(' + color + ',' + (.16 + strength*.84) + ')"></span>';
  }).join('');
  return '<h3 class="lab-title">Embedding space</h3><p class="lab-note">Each square is one component of the current request vector. Hover to inspect its value.</p>' +
    '<div class="vector-grid">' + cells + '</div><div class="legend"><span>First 48 of 384 dimensions</span><span>− violet · + gold</span></div>' +
    '<div class="lab-label" style="margin-top:18px">Similarity ranking</div>' +
    current.results.slice(0,4).map(r => '<div class="prediction" style="grid-template-columns:minmax(0,1fr) 55px 42px"><span>' +
      esc(r.title) + '</span><div class="bar-track"><div class="bar-fill" style="width:' + Math.max(0, Math.min(100,r.similarity*100)) +
      '%"></div></div><span>' + r.similarity.toFixed(2) + '</span></div>').join('') +
    '<p class="lab-note">Cosine similarity compares vector direction. Ranking also uses genre matches and explicit filters.</p>';
}

function tokensMarkup(tokens) {
  return '<div class="token-list">' + tokens.map(t => '<span class="token">' + esc(t.text === ' ' ? '␠' : t.text) +
    '<small>' + esc(t.id ?? '—') + '</small></span>').join('') + '</div>';
}

function bpe() {
  const b = labData.bpe, step = Math.min(mergeStep, b.steps.length);
  const m = step ? b.steps[step-1] : null;
  return '<h3 class="lab-title">Byte pair encoding</h3><p class="lab-note">Start with UTF-8 bytes. Repeatedly merge the most frequent adjacent pair in a small training corpus.</p>' +
    '<div class="lab-controls"><button id="mergePrev" ' + (step===0?'disabled':'') + '>←</button><span class="lab-label" style="margin:0">Merge ' + step + ' / ' + b.steps.length +
    '</span><button id="mergeNext" ' + (step===b.steps.length?'disabled':'') + '>→</button></div>' +
    (m ? '<div class="code-box merge-row"><b>' + esc(m.left) + '</b> + <b>' + esc(m.right) + '</b> → <b>' + esc(m.merged) + '</b> (' + m.count + ' pairs)</div>' :
      '<div class="code-box">Initial byte tokens before merges</div>') +
    '<div class="lab-label" style="margin-top:14px">Current text · token IDs</div>' + tokensMarkup(b.stages[step]) +
    '<p class="lab-note">This teaching tokenizer learns 16 merges from a tiny corpus. The retrieval encoder uses its own pretrained tokenizer.</p>' +
    '<div class="lab-label">Encoder tokens</div>' + tokensMarkup(current.tokens);
}

function attention() {
  const g = labData.gpt, tokens = g.tokens.slice(0,12), n = tokens.length;
  selectedToken = Math.min(selectedToken,n-1);
  let cells = '<span></span>' + tokens.map(t => '<span class="heat-label" title="' + esc(t.text) + '">' + esc(t.text) + '</span>').join('');
  for (let i=0;i<n;i++) {
    cells += '<span class="heat-label">' + esc(tokens[i].text) + '</span>';
    for (let j=0;j<n;j++) {
      const value = g.attention[i][j];
      cells += '<span class="heat-cell" title="' + esc(tokens[i].text) + ' → ' + esc(tokens[j].text) + ': ' + value + '" style="background:' +
        (j>i ? '#202737' : 'rgba(157,132,255,' + (.13 + value*.87) + ')') + ';' + (i===selectedToken?'outline:1px solid #e0d7ff;':'') + '"></span>';
    }
  }
  const t = tokens[selectedToken];
  return '<h3 class="lab-title">Causal self-attention</h3><p class="lab-note">Rows are attending tokens. Columns are tokens they can read. Brighter cells carry more attention.</p>' +
    '<div class="heatmap" style="grid-template-columns:44px repeat(' + n + ',minmax(0,1fr))">' + cells + '</div>' +
    '<div class="lab-label">Inspect a token</div><div class="token-list">' + tokens.map((w,i) =>
      '<button class="token" data-token="' + i + '" style="' + (i===selectedToken?'border-color:#d4c6ff':'') + '">' + esc(w.text) + '</button>').join('') + '</div>' +
    '<div class="code-box">Position ' + t.position + ' · token ID ' + t.id + '</div>' +
    '<p class="lab-note">Sinusoidal positional values for this token (first six dimensions)</p>' +
    '<div class="formula">[' + g.position_vectors[selectedToken].join(', ') + ']</div>' +
    '<p class="lab-note">Actual attention from the educational transformer. Future tokens are masked.</p>';
}

function gpt() {
  const g = labData.gpt;
  const stages = [
    ['Embed + position','Token IDs become vectors. Sinusoidal position values add information about sequence order.'],
    ['Causal attention','Each token combines information from itself and earlier tokens using query, key and value projections.'],
    ['Feed-forward','A small network transforms each token representation. Residual connections preserve a path through the block.'],
    ['Output head','The final representation is projected to vocabulary logits. Softmax converts them to next-token probabilities.']
  ];
  return '<h3 class="lab-title">A tiny GPT</h3><p class="lab-note">Token embeddings + positional encoding → causal attention → feed-forward layer → next-token probabilities.</p>' +
    '<div class="lab-label">Transformer architecture · select a stage</div><div class="model-chain">' +
    stages.map((s,i) => '<button class="' + (i===modelStage?'chosen':'') + '" data-stage="' + i + '">' + (i+1) + ' · ' + s[0] + '</button>').join('') +
    '</div><p class="lab-note">' + stages[modelStage][1] + '</p>' +
    '<div class="lab-controls"><button id="teachingPrompt">Load teaching prompt</button></div>' +
    '<div class="lab-label">Input tokens</div>' + tokensMarkup(g.tokens) +
    '<div class="lab-label">Next-token predictions</div>' + g.predictions.map((p,i) =>
      '<div class="prediction"><button class="small-btn" data-predict="' + i + '">' + esc(p.token) + '</button><div class="bar-track"><div class="bar-fill" style="width:' +
      (p.probability*100) + '%"></div></div><span>' + (p.probability*100).toFixed(1) + '%</span></div>').join('') +
    '<p class="lab-note">Select a prediction to append it and run the model again. All weights in this educational transformer are trained on a tiny corpus.</p>' +
    '<div class="lab-label">Model details</div><div class="code-box formula">32 dimensions · 1 attention block<br>' + g.vocabulary_size + ' vocabulary tokens</div>';
}

function apiLab() {
  const response = {mode:current.mode, source:current.source, encoder:current.encoder, intent:current.intent,
    results:current.results.slice(0,2).map(r => ({title:r.title, year:r.year, similarity:r.similarity}))};
  return '<h3 class="lab-title">Python + FastAPI</h3><p class="lab-note">The browser sends JSON to a Python endpoint. FastAPI validates the request and returns ranked catalog data.</p>' +
    '<div class="lab-label">POST /api/recommend · request</div><pre class="code-box">' +
    esc(JSON.stringify({text:current.query},null,2)) + '</pre>' +
    '<div class="lab-label" style="margin-top:14px">Response · selected fields</div><pre class="code-box">' +
    esc(JSON.stringify(response,null,2)) + '</pre><p class="lab-note">The server keeps the Omnix API key private. The browser receives only the recommendation response.</p>';
}

function renderLab() {
  if (!current) return;
  document.querySelectorAll('[data-tab]').forEach(b => b.setAttribute('aria-selected', String(b.dataset.tab === tab)));
  $('#labSource').textContent = tab === 'pipeline' || tab === 'vectors' ? current.encoder + ' · ' + current.mode :
    tab === 'api' ? 'FastAPI · live response' : 'Educational model · local computation';
  if (tab === 'pipeline') $('#labContent').innerHTML = pipeline();
  else if (tab === 'vectors') $('#labContent').innerHTML = vectors();
  else if (tab === 'api') $('#labContent').innerHTML = apiLab();
  else if (!labData) $('#labContent').innerHTML = '<div class="empty">Loading the educational model…</div>';
  else $('#labContent').innerHTML = tab === 'bpe' ? bpe() : tab === 'attention' ? attention() : gpt();
}

async function submitQuery() {
  const text = $('#query').value.trim();
  if (!text) { $('#inputStatus').textContent = 'Enter a request or use the microphone first.'; return; }
  if (recording && recognition) recognition.stop();
  const ticket = ++searchRequest;
  $('#searchBtn').disabled = true; $('#searchBtn').textContent = 'Searching…';
  $('#inputStatus').textContent = 'Interpreting your request and ranking the catalog…';
  try {
    const data = await api('/api/recommend', {text});
    if (ticket !== searchRequest) return;
    renderResults(data); renderLab(); refreshLab(text);
    $('#inputStatus').textContent = 'Request processed · ' + data.mode + ' · ' + data.candidate_count + ' candidates';
  } catch (e) {
    $('#inputStatus').textContent = 'Live search is unavailable. Please try again shortly.';
  } finally {
    if (ticket === searchRequest) {
      $('#searchBtn').disabled = false; $('#searchBtn').innerHTML = 'Find recommendations ' + icon('arrow');
    }
  }
}

$('#queryForm').addEventListener('submit', e => {e.preventDefault(); submitQuery();});
document.querySelectorAll('[data-prompt]').forEach(b => b.addEventListener('click', () => {
  $('#query').value = b.dataset.prompt; submitQuery();
}));
document.querySelectorAll('[data-tab]').forEach(b => b.addEventListener('click', () => {
  tab = b.dataset.tab; renderLab();
}));
$('#labContent').addEventListener('click', async e => {
  const button = e.target.closest('button');
  if (!button) return;
  if (button.id === 'mergeNext') {mergeStep++; renderLab();}
  if (button.id === 'mergePrev') {mergeStep--; renderLab();}
  if (button.dataset.token !== undefined) {selectedToken = Number(button.dataset.token); renderLab();}
  if (button.dataset.stage !== undefined) {modelStage = Number(button.dataset.stage); renderLab();}
  if (button.id === 'teachingPrompt') {
    labData = await api('/api/lab', {text:'a light action movie with a'});
    renderLab();
  }
  if (button.dataset.predict !== undefined && labData) {
    const word = labData.gpt.predictions[Number(button.dataset.predict)].token;
    const text = labData.gpt.tokens.map(t => t.text).join(' ') + ' ' + word;
    labData = await api('/api/lab', {text:text.slice(-160)});
    renderLab();
  }
});

$('#voiceBtn').addEventListener('click', () => {
  if (recording && recognition) {recognition.stop(); return;}
  const Speech = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!Speech) {
    $('#inputStatus').textContent = 'Speech recognition is unavailable in this browser. Try Chrome or Edge, or type your request.';
    return;
  }
  recognition = new Speech(); recognition.lang = 'en-US'; recognition.interimResults = true;
  recognition.continuous = false;
  recognition.onstart = () => {
    recording = true; $('#voiceBtn').classList.add('recording');
    $('#voiceBtn span').textContent = 'Stop recording';
    $('#inputStatus').textContent = 'Listening… Your browser may send audio to its speech service.';
  };
  recognition.onresult = e => {
    let transcript = '';
    for (let i=0;i<e.results.length;i++) transcript += e.results[i][0].transcript;
    $('#query').value = transcript.trim();
  };
  recognition.onerror = e => {$('#inputStatus').textContent = 'Microphone error: ' + e.error + '. You can type your request instead.';};
  recognition.onend = () => {
    recording = false; $('#voiceBtn').classList.remove('recording'); $('#voiceBtn span').textContent = 'Use microphone';
    if (!$('#inputStatus').textContent.startsWith('Microphone error')) $('#inputStatus').textContent = 'Recording ended. Review the transcript, then find recommendations.';
  };
  try {recognition.start();} catch (e) {$('#inputStatus').textContent = 'Could not start the microphone.';}
});
$('#labNav').addEventListener('click', () => {$('#labNav').classList.add('active'); $('#discoverNav').classList.remove('active');});
$('#discoverNav').addEventListener('click', () => {$('#discoverNav').classList.add('active'); $('#labNav').classList.remove('active');});

async function init() {
  try {
    const data = await api('/api/demo');
    renderResults(data); renderLab(); refreshLab(data.query);
    $('#systemStatus').textContent = 'System online';
  } catch (e) {
    $('#systemStatus').textContent = 'Search unavailable';
    $('#results').innerHTML = '<div class="empty">Live catalog could not be loaded. Submit a request to try again.</div>';
  }
}
init();

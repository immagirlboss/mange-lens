import { useState, useRef, useCallback } from "react";

const API = "http://localhost:5001/api";

const css = `
  @import url('https://fonts.googleapis.com/css2?family=Archivo+Black&family=Archivo:ital,wght@0,400;0,500;1,400&family=Noto+Serif+JP:wght@400;700;900&family=Space+Mono:ital,wght@0,400;0,700;1,400&display=swap');

  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

  :root {
    --black: #0a0a0a;
    --white: #f7f5f0;
    --red: #e8150a;
    --yellow: #ffe600;
    --grey: #d4d0c8;
    --midgrey: #888;
    --border: 2.5px solid #0a0a0a;
    --border-thick: 4px solid #0a0a0a;
  }

  html { background: var(--white); }

  body {
    background: var(--white);
    color: var(--black);
    font-family: 'Archivo', sans-serif;
    font-size: 14px;
    line-height: 1.4;
  }

  body::before {
    content: '';
    position: fixed;
    inset: 0;
    background-image: radial-gradient(circle, #0a0a0a 1px, transparent 1px);
    background-size: 18px 18px;
    opacity: 0.04;
    pointer-events: none;
    z-index: 0;
  }

  .app {
    position: relative;
    z-index: 1;
    max-width: 1080px;
    margin: 0 auto;
    padding: 0 0 80px;
  }

  header {
    border-bottom: var(--border-thick);
    display: grid;
    grid-template-columns: 1fr auto;
    align-items: stretch;
  }

  .header-left {
    padding: 28px 28px 24px;
    border-right: var(--border-thick);
  }

  .logo {
    font-family: 'Archivo Black', sans-serif;
    font-size: clamp(2rem, 5vw, 3.6rem);
    line-height: 0.92;
    letter-spacing: -0.02em;
    text-transform: uppercase;
  }

  .logo-line2 {
    display: block;
    color: var(--red);
    font-size: clamp(1.6rem, 4vw, 2.8rem);
  }

  .header-sub {
    font-family: 'Space Mono', monospace;
    font-size: 0.62rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--midgrey);
    margin-top: 10px;
  }

  .header-right {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    justify-content: space-between;
    padding: 16px 20px;
    background: var(--black);
    color: var(--white);
    min-width: 160px;
  }

  .header-badge {
    font-family: 'Space Mono', monospace;
    font-size: 0.58rem;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    line-height: 1.6;
    text-align: right;
  }

  .header-jp {
    font-family: 'Noto Serif JP', serif;
    font-size: 1.8rem;
    font-weight: 900;
    color: var(--yellow);
    line-height: 1;
  }

  .pipeline-track {
    display: grid;
    grid-template-columns: 1fr 1fr 1fr;
    border-bottom: var(--border-thick);
  }

  .stage-node {
    padding: 14px 20px;
    border-right: var(--border);
    position: relative;
    transition: background 0.15s;
  }
  .stage-node:last-child { border-right: none; }
  .stage-node.active { background: var(--yellow); }
  .stage-node.done { background: var(--black); color: var(--white); }

  .stage-num {
    font-family: 'Archivo Black', sans-serif;
    font-size: 2rem;
    line-height: 1;
    color: var(--grey);
  }
  .stage-node.active .stage-num { color: var(--black); }
  .stage-node.done .stage-num { color: var(--yellow); }

  .stage-name {
    font-family: 'Archivo Black', sans-serif;
    font-size: 0.72rem;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    margin-top: 4px;
  }

  .stage-desc {
    font-family: 'Space Mono', monospace;
    font-size: 0.55rem;
    color: var(--midgrey);
    margin-top: 2px;
  }
  .stage-node.done .stage-desc { color: var(--grey); }

  .main-grid {
    display: grid;
    grid-template-columns: 320px 1fr;
    border-bottom: var(--border-thick);
    min-height: 600px;
  }

  @media (max-width: 780px) {
    .main-grid { grid-template-columns: 1fr; }
    .pipeline-track { grid-template-columns: 1fr; }
    header { grid-template-columns: 1fr; }
  }

  .left-panel {
    border-right: var(--border-thick);
    display: flex;
    flex-direction: column;
  }

  .upload-zone {
    flex: 1;
    border-bottom: var(--border);
    position: relative;
    overflow: hidden;
    cursor: pointer;
    min-height: 280px;
    background: var(--white);
    transition: background 0.15s;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .upload-zone:hover { background: #eeece8; }
  .upload-zone.drag { background: var(--yellow); }
  .upload-zone img { width: 100%; height: 100%; object-fit: contain; position: absolute; inset: 0; }

  .upload-inner { text-align: center; padding: 2rem; pointer-events: none; }
  .upload-cross { font-family: 'Archivo Black', sans-serif; font-size: 4rem; line-height: 1; color: var(--grey); display: block; margin-bottom: 8px; }
  .upload-label { font-family: 'Archivo Black', sans-serif; font-size: 0.75rem; letter-spacing: 0.1em; text-transform: uppercase; color: var(--midgrey); }
  .upload-sub { font-family: 'Space Mono', monospace; font-size: 0.58rem; color: var(--grey); margin-top: 6px; }

  .img-swap {
    position: absolute; bottom: 0; left: 0; right: 0;
    background: rgba(10,10,10,0.85); padding: 8px; text-align: center;
    font-family: 'Space Mono', monospace; font-size: 0.6rem;
    letter-spacing: 0.1em; color: var(--yellow); text-transform: uppercase;
    opacity: 0; transition: opacity 0.15s;
    z-index: 5;
  }
  .upload-zone:hover .img-swap { opacity: 1; }
  
  .char-badge-container {
      position: absolute; top: 10px; right: 10px; z-index: 5;
      background: var(--white); border: var(--border);
      padding: 6px 10px; font-family: 'Space Mono', monospace; 
      font-size: 0.6rem; text-transform: uppercase; box-shadow: 2px 2px 0 var(--black);
  }

  .confirm-overlay {
    position: absolute; inset: 0; background: rgba(255,255,255,0.95);
    z-index: 10; display: flex; flex-direction: column; align-items: stretch;
    padding: 16px; border-top: var(--border); overflow-y: auto; text-align: left;
    cursor: default;
  }
  .confirm-title { font-family: 'Archivo Black', sans-serif; font-size: 0.9rem; text-transform: uppercase; margin-bottom: 10px; color: var(--red); }
  .confirm-card { 
      border: var(--border); padding: 8px; margin-bottom: 8px; cursor: pointer;
      font-family: 'Space Mono', monospace; font-size: 0.65rem; background: var(--white);
  }
  .confirm-card.selected { background: var(--yellow); }
  .confirm-input {
      width: 100%; border: var(--border); padding: 8px; font-family: 'Space Mono', monospace;
      font-size: 0.7rem; margin-bottom: 10px;
  }
  .confirm-btn {
      background: var(--black); color: var(--yellow); font-family: 'Archivo Black', sans-serif;
      padding: 10px; border: none; cursor: pointer; text-transform: uppercase; margin-bottom: 5px;
  }
  .skip-btn {
      background: none; border: none; font-family: 'Space Mono', monospace; font-size: 0.6rem;
      text-decoration: underline; cursor: pointer; color: var(--midgrey);
  }

  .run-btn {
    background: var(--black); color: var(--white); border: none;
    padding: 18px; font-family: 'Archivo Black', sans-serif;
    font-size: 1rem; letter-spacing: 0.12em; text-transform: uppercase;
    cursor: pointer; transition: background 0.15s; border-bottom: var(--border);
    display: flex; align-items: center; justify-content: center; gap: 10px;
  }
  .run-btn:hover:not(:disabled) { background: var(--red); }
  .run-btn:disabled { background: var(--grey); color: var(--midgrey); cursor: not-allowed; }
  .run-btn.running { background: var(--yellow); color: var(--black); }

  .spinner { width: 16px; height: 16px; border: 2.5px solid currentColor; border-top-color: transparent; border-radius: 50%; animation: spin 0.6s linear infinite; }
  @keyframes spin { to { transform: rotate(360deg); } }

  .presets-label {
    padding: 10px 16px 6px;
    font-family: 'Space Mono', monospace; font-size: 0.58rem;
    letter-spacing: 0.15em; text-transform: uppercase; color: var(--midgrey);
    border-bottom: var(--border);
  }

  .preset-btn {
    width: 100%; background: none; border: none; border-bottom: var(--border);
    padding: 12px 16px; cursor: pointer;
    display: flex; align-items: center; justify-content: space-between;
    gap: 8px; transition: background 0.1s; text-align: left;
  }
  .preset-btn:hover { background: #eeece8; }
  .preset-btn.selected { background: var(--yellow); }
  .preset-btn:last-child { border-bottom: none; }

  .preset-jp { font-family: 'Noto Serif JP', serif; font-size: 1.1rem; font-weight: 700; color: var(--black); }
  .preset-tag { font-family: 'Space Mono', monospace; font-size: 0.52rem; letter-spacing: 0.08em; color: var(--midgrey); text-align: right; flex-shrink: 0; }

  .right-panel { display: flex; flex-direction: column; }

  .empty-state {
    flex: 1; display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    padding: 3rem; text-align: center; gap: 16px;
  }
  .empty-big { font-family: 'Archivo Black', sans-serif; font-size: clamp(3rem, 8vw, 6rem); line-height: 1; color: var(--grey); letter-spacing: -0.03em; text-transform: uppercase; }
  .empty-sub { font-family: 'Space Mono', monospace; font-size: 0.65rem; letter-spacing: 0.1em; color: var(--midgrey); text-transform: uppercase; }

  .result-card { border-bottom: var(--border-thick); animation: popIn 0.25s cubic-bezier(0.34, 1.56, 0.64, 1) forwards; opacity: 0; position: relative; }
  .result-card.s2 { animation-delay: 0.1s; }
  .result-card.s3 { animation-delay: 0.2s; }
  @keyframes popIn { from { opacity: 0; transform: translateY(8px) scale(0.99); } to { opacity: 1; transform: translateY(0) scale(1); } }

  .card-header { display: flex; align-items: stretch; border-bottom: var(--border); }
  .card-num { font-family: 'Archivo Black', sans-serif; font-size: 2.2rem; line-height: 1; padding: 12px 16px; border-right: var(--border); min-width: 70px; text-align: center; align-self: center; }
  .s1 .card-num { background: var(--black); color: var(--yellow); }
  .s2 .card-num { background: var(--red); color: var(--white); }
  .s3 .card-num { background: var(--yellow); color: var(--black); }

  .card-title-block { padding: 10px 16px; flex: 1; display: flex; flex-direction: column; justify-content: center; }
  .card-title { font-family: 'Archivo Black', sans-serif; font-size: 0.78rem; letter-spacing: 0.08em; text-transform: uppercase; }
  .card-sub { font-family: 'Space Mono', monospace; font-size: 0.55rem; color: var(--midgrey); margin-top: 3px; letter-spacing: 0.06em; }
  .card-body { padding: 20px; }

  .badge-voice {
      position: absolute; top: 12px; right: 16px; font-family: 'Space Mono', monospace;
      font-size: 0.5rem; letter-spacing: 0.05em; padding: 4px 8px; border: var(--border);
      text-transform: uppercase; background: var(--white);
  }
  .badge-voice.cache { background: #d4ead4; }
  .badge-voice.synthesized { background: #d4e0ea; }
  .badge-voice.fallback { background: var(--yellow); }
  .badge-voice.none { background: var(--grey); }

  .ocr-text { font-family: 'Noto Serif JP', serif; font-size: 2.4rem; font-weight: 900; line-height: 1.3; margin-bottom: 12px; border-left: 5px solid var(--black); padding-left: 16px; }
  .ocr-text-sml { font-family: 'Noto Serif JP', serif; font-size: 1.2rem; font-weight: 700; margin-bottom: 6px; }

  .ocr-meta-row { display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 10px; }
  .meta-chip { font-family: 'Space Mono', monospace; font-size: 0.6rem; letter-spacing: 0.08em; padding: 3px 8px; border: 1.5px solid var(--black); text-transform: uppercase; }
  .meta-chip.ok { background: var(--black); color: var(--white); }

  .ctx-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 0; border: var(--border); margin-bottom: 12px; }
  .ctx-cell { padding: 10px 14px; border-right: var(--border); border-bottom: var(--border); }
  .ctx-cell:nth-child(even) { border-right: none; }
  .ctx-cell:nth-last-child(-n+2) { border-bottom: none; }
  .ctx-key { font-family: 'Space Mono', monospace; font-size: 0.52rem; letter-spacing: 0.12em; text-transform: uppercase; color: var(--midgrey); margin-bottom: 4px; }
  .ctx-val { font-family: 'Archivo Black', sans-serif; font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.04em; }
  .ctx-note-text { font-family: 'Archivo', sans-serif; font-size: 0.78rem; color: #444; margin-top: 3px; font-style: italic; }

  .tag { display: inline-block; font-family: 'Space Mono', monospace; font-size: 0.58rem; padding: 2px 7px; border: 1.5px solid; margin: 2px 3px 2px 0; letter-spacing: 0.06em; text-transform: uppercase; }
  .tag-b { border-color: var(--black); color: var(--black); }
  .tag-r { border-color: var(--red); color: var(--red); }
  .tag-fill { background: var(--black); color: var(--white); border-color: var(--black); }

  .cultural-note { margin-top: 12px; padding: 10px 14px; background: var(--black); color: var(--white); font-family: 'Archivo', sans-serif; font-size: 0.8rem; line-height: 1.6; font-style: italic; }
  .cultural-note::before { content: 'INSTRUCTION'; display: block; font-family: 'Space Mono', monospace; font-size: 0.52rem; letter-spacing: 0.15em; color: var(--yellow); font-style: normal; margin-bottom: 5px; }

  .trans-split { display: grid; grid-template-columns: 1fr 1fr; border: var(--border); margin-bottom: 12px; }
  .trans-half { padding: 16px; }
  .trans-half.cultural { border-left: var(--border); background: var(--black); color: var(--white); }
  .trans-type-label { font-family: 'Space Mono', monospace; font-size: 0.55rem; letter-spacing: 0.15em; text-transform: uppercase; margin-bottom: 10px; padding-bottom: 8px; border-bottom: 1.5px solid currentColor; opacity: 0.5; }
  .trans-half.cultural .trans-type-label { opacity: 1; color: var(--yellow); }
  .trans-quote { font-family: 'Archivo', sans-serif; font-size: 1.1rem; line-height: 1.5; font-style: italic; }

  .loss-row { display: flex; align-items: center; gap: 8px; margin-top: 10px; }
  .loss-label { font-family: 'Space Mono', monospace; font-size: 0.52rem; letter-spacing: 0.08em; text-transform: uppercase; color: var(--midgrey); }
  .loss-pill { font-family: 'Archivo Black', sans-serif; font-size: 0.6rem; letter-spacing: 0.08em; text-transform: uppercase; padding: 2px 8px; }
  .loss-none { background: #d4ead4; color: #1a5c1a; }
  .loss-low { background: #d4e0ea; color: #1a395c; }
  .loss-medium { background: var(--yellow); color: var(--black); }
  .loss-high { background: var(--red); color: var(--white); }

  .tn-block { padding: 14px 16px; border: var(--border); border-left: 5px solid var(--red); background: #fdf8f0; font-family: 'Archivo', sans-serif; font-size: 0.82rem; line-height: 1.65; color: #333; font-style: italic; }
  .tn-block::before { content: 'TN: '; font-family: 'Archivo Black', sans-serif; font-size: 0.65rem; letter-spacing: 0.1em; color: var(--red); font-style: normal; }

  .loss-note-block { margin-top: 10px; padding: 10px 14px; border-left: 5px solid var(--midgrey); background: #f5f3ee; font-family: 'Space Mono', monospace; font-size: 0.65rem; line-height: 1.6; color: #555; }
  .loss-note-block::before { content: 'LOSS: '; font-weight: 700; color: var(--black); }
  
  .glossary-warning { margin-bottom: 12px; padding: 10px; background: #fff0f0; border: 2px solid var(--red); color: var(--red); font-family: 'Space Mono', monospace; font-size: 0.6rem; }
  .glossary-warning strong { font-family: 'Archivo Black', sans-serif; text-transform: uppercase; }

  .loading-row { padding: 20px; display: flex; align-items: center; gap: 14px; border-bottom: var(--border); background: repeating-linear-gradient(-45deg, var(--white), var(--white) 6px, #f0eee9 6px, #f0eee9 12px); }
  .loading-label { font-family: 'Archivo Black', sans-serif; font-size: 0.72rem; letter-spacing: 0.1em; text-transform: uppercase; }

  .error-row { padding: 16px 20px; background: var(--red); color: var(--white); font-family: 'Space Mono', monospace; font-size: 0.65rem; line-height: 1.6; border-bottom: var(--border-thick); }
  .error-row::before { content: '⚠ ERROR: '; font-family: 'Archivo Black'; }
`;

const PRESETS = [
  { label: "空気読めよ", hint: "idiom · casual", text: "空気読めよ", character: "Todo Aoi", scene: "casual confrontation" },
  { label: "後は頼みます", hint: "death · senpai", text: "後は頼みます", character: "Nanami Kento", scene: "dying last words to Yuji" },
  { label: "余に触れるな", hint: "archaic · imperial", text: "余に触れるな", character: "Sukuna", scene: "battle, lowly sorcerer" },
  { label: "忠義を尽くすのみ", hint: "ambiguous · heian", text: "忠義を尽くすのみ", character: "Uraume", scene: "devotion to Sukuna" },
];

function PipelineTrack({ stage }) {
  const stages = [
    { num: "01", name: "OCR", desc: "Extraction", key: 1 },
    { num: "02", name: "Context", desc: "Analysis", key: 2 },
    { num: "03", name: "Translate", desc: "Adaptation", key: 3 },
  ];
  return (
    <div className="pipeline-track">
      {stages.map((s) => (
        <div key={s.key} className={`stage-node ${stage === s.key ? "active" : stage > s.key ? "done" : ""}`}>
          <div className="stage-num">{s.num}</div>
          <div className="stage-name">{s.name}</div>
          <div className="stage-desc">{s.desc}</div>
        </div>
      ))}
    </div>
  );
}

function OCRCard({ data }) {
  return (
    <div className="result-card s1">
      <div className="card-header">
        <div className="card-num">01</div>
        <div className="card-title-block">
          <div className="card-title">OCR — Text Extracted</div>
          <div className="card-sub">{data.bubbles ? data.bubbles.length : 1} bubbles · {data.character_count || 0} chars</div>
        </div>
      </div>
      <div className="card-body">
        {data.bubbles ? data.bubbles.map((b, i) => (
            <div key={i} className="ocr-text-sml" style={{borderLeft: "3px solid var(--black)", paddingLeft: 10, marginBottom: 10}}>
                {b.text}
                <div style={{fontFamily: "'Space Mono', monospace", fontSize: "0.5rem", color: "#888"}}>TYPE: {b.type} | ORDER: {b.reading_order}</div>
            </div>
        )) : <div className="ocr-text">{data.text}</div>}
      </div>
    </div>
  );
}

function ContextCard({ data, voiceProfile }) {
  const confClass = data.confidence < 41 ? "conf-low" : data.confidence < 71 ? "conf-med" : "conf-high";
  return (
    <div className="result-card s2">
      {voiceProfile && (
          <div className={`badge-voice ${voiceProfile.source}`}>Voice: {voiceProfile.character} [{voiceProfile.source}]</div>
      )}
      <div className="card-header">
        <div className="card-num">02</div>
        <div className="card-title-block">
          <div className="card-title">Context Analyzer</div>
          <div className="card-sub">Register · Speech Levels · Idioms</div>
        </div>
      </div>
      <div className="card-body">
        <div className="ctx-grid">
          <div className="ctx-cell">
            <div className="ctx-key">Register</div>
            <div className="ctx-val">{data.register}</div>
          </div>
          <div className="ctx-cell">
            <div className="ctx-key">Confidence</div>
            <div className={`ctx-val ${confClass}`}>{data.confidence}%</div>
          </div>
          <div className="ctx-cell">
            <div className="ctx-key">Level</div>
            <div className="ctx-val">{data.speech_level}</div>
          </div>
          <div className="ctx-cell">
            <div className="ctx-key">Pronoun</div>
            <div className="ctx-val">{data.first_person_pronoun || "null"}</div>
          </div>
          <div className="ctx-cell">
            <div className="ctx-key">Speaker Tone</div>
            <div className="ctx-note-text" style={{marginTop: 0}}>{data.speaker_tone}</div>
          </div>
          <div className="ctx-cell">
            <div className="ctx-key">Archetype</div>
            <div className="ctx-note-text" style={{marginTop: 0}}>{data.detected_character_archetype}</div>
          </div>
        </div>
        
        {data.ocr_quality_flags?.length > 0 && (
            <div style={{marginBottom: 12, padding: 8, background: 'var(--red)', color: 'var(--white)', fontFamily: 'Space Mono', fontSize: '0.6rem'}}>
                <strong>⚠ OCR QUALITY WARNING:</strong> {data.ocr_quality_flags.join(', ')}
            </div>
        )}

        {data.idioms && data.idioms.length > 0 && <div>
          {data.idioms.map(id => (
            <div key={id.phrase} style={{marginBottom: 6}}>
              <span className="tag tag-r">{id.phrase}</span>
              <span style={{ fontFamily: "'Space Mono',monospace", fontSize: "0.6rem", color: "#555" }}>→ {id.cultural}</span>
            </div>
          ))}
        </div>}
        {data.untranslatable_concepts && data.untranslatable_concepts.length > 0 && <div style={{marginTop: 10}}>
          {data.untranslatable_concepts.map(c => (
            <div key={c.term} style={{marginBottom: 6}}>
              <span className="tag tag-b">{c.term}</span>
              <span style={{ fontFamily: "'Space Mono',monospace", fontSize: "0.6rem", color: "#555" }}>→ {c.explanation}</span>
            </div>
          ))}
        </div>}
        {data.translation_instructions && <div className="cultural-note">{data.translation_instructions}</div>}
      </div>
    </div>
  );
}

function TranslationCard({ data }) {
  return (
    <div className="result-card s3">
      <div className="card-header">
        <div className="card-num">03</div>
        <div className="card-title-block">
          <div className="card-title">Translation Engine</div>
          <div className="card-sub">{data.confidence}% confidence</div>
        </div>
      </div>
      <div className="card-body">
        {data.glossary_violations?.length > 0 && (
            <div className="glossary-warning">
                <strong>⚠ {data.glossary_violations.length} Glossary Inconsistencies</strong><br/>
                {data.glossary_violations.map((v, i) => (
                    <span key={i}>"{v.jp_term}" should be "{v.expected_en}" ({v.canon_source})<br/></span>
                ))}
            </div>
        )}
        <div className="trans-split">
          <div className="trans-half">
            <div className="trans-type-label">Literal Translation</div>
            <div className="trans-quote">"{data.literal}"</div>
          </div>
          <div className="trans-half cultural">
            <div className="trans-type-label">★ Cultural Translation</div>
            <div className="trans-quote">"{data.cultural}"</div>
            {data.cultural_loss && (
              <div className="loss-row">
                <span className="loss-label">Cultural Loss:</span>
                <span className={`loss-pill loss-${data.cultural_loss.toLowerCase()}`}>{data.cultural_loss}</span>
              </div>
            )}
          </div>
        </div>
        {data.tags?.length > 0 && (
          <div style={{ marginBottom: 12 }}>
            {data.tags.map(f => <span key={f} className="tag tag-b">{f}</span>)}
          </div>
        )}
        <div className="tn-block">{data.translator_note}</div>
        {data.cultural_loss_reason && <div className="loss-note-block">{data.cultural_loss_reason}</div>}
      </div>
    </div>
  );
}

function LoadingRow({ text }) {
  return (
    <div className="loading-row">
      <div className="spinner" style={{ color: "var(--black)" }} />
      <div className="loading-label">{text}</div>
    </div>
  );
}

export default function App() {
  const [imageBase64, setImageBase64] = useState(null);
  const [imagePreview, setImagePreview] = useState(null);
  const [presetText, setPresetText] = useState(null);
  const [presetMeta, setPresetMeta] = useState({ character: "", scene: "" });
  const [drag, setDrag] = useState(false);
  // Pipeline Orchestration State
  const [pipelineStage, setPipelineStage] = useState(0);
  const [loading, setLoading] = useState(null);
  
  // OCR & Character Identification Results
  const [ocrResult, setOcrResult] = useState(null);
  const [characterIdResult, setCharacterIdResult] = useState(null);
  const [confirmNeeded, setConfirmNeeded] = useState(null);
  
  // Results stored per-bubble (keyed by bubble ID)
  const [voiceProfiles, setVoiceProfiles] = useState({});
  const [contextResults, setContextResults] = useState({});
  const [translationResults, setTranslationResults] = useState({});
  
  const [error, setError] = useState(null);
  const [confirmInput, setConfirmInput] = useState("");
  const [selectedCandidate, setSelectedCandidate] = useState(null);
  const [showCues, setShowCues] = useState(false);

  const fileRef = useRef();

  const handleFile = useCallback((file) => {
    if (!file?.type.startsWith("image/")) return;
    const reader = new FileReader();
    reader.onload = (e) => {
      setImagePreview(e.target.result);
      setImageBase64(e.target.result.split(",")[1]);
      setPresetText(null);
      resetState();
    };
    reader.readAsDataURL(file);
  }, []);

  const selectPreset = (p) => {
    setPresetText(p.text);
    setPresetMeta({ character: p.character, scene: p.scene });
    setImagePreview(null); setImageBase64(null);
    resetState();
  };
  
  const resetState = () => {
      setOcrResult(null); setCharacterIdResult(null); setConfirmNeeded(null);
      setContextResults({}); setTranslationResults({}); setVoiceProfiles({});
      setPipelineStage(0); setError(null); setShowCues(false);
  };

  const canRun = (imageBase64 || presetText) && !loading;
  
  const confirmCharacter = async (charName, series) => {
      setLoading("Resuming pipeline...");
      try {
          await fetch(`${API}/confirm-character`, {
              method: "POST",
              headers: {"Content-Type": "application/json"},
              body: JSON.stringify({
                  pipeline_id: confirmNeeded.pipeline_id,
                  character_name: charName,
                  series: series
              })
          });
          setConfirmNeeded(null);
      } catch(err) {
          setError("Failed to confirm character.");
          setLoading(null);
      }
  };

  /**
   * CORE PIPELINE EXECUTION
   * This is a streaming implementation using Server-Sent Events (SSE).
   * It allows us to update the UI step-by-step (OCR -> Character ID -> Context -> Translation)
   * instead of waiting for a single giant request to finish.
   */
  const runPipeline = async () => {
    resetState();
    setPipelineStage(1);
    setLoading("Initializing pipeline stream...");

    try {
      const res = await fetch(`${API}/pipeline/stream`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ 
          image: imageBase64, 
          text: presetText
        })
      });

      if (!res.ok) throw new Error("Server rejected stream request");

      const reader = res.body.getReader();
      const decoder = new TextDecoder("utf-8");
      let buffer = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const parts = buffer.split("\n\n");
        buffer = parts.pop();

        for (const part of parts) {
          if (part.startsWith("data: ")) {
            const dataStr = part.replace("data: ", "").trim();
            if (!dataStr) continue;
            
            const eventPayload = JSON.parse(dataStr);
            
            if (eventPayload.event === "pipeline_error") {
                setError(`Stage ${eventPayload.data.stage} | ${eventPayload.data.error}: ${eventPayload.data.detail}`);
                setLoading(null);
                return;
            } else if (eventPayload.event === "ocr_complete") {
                setOcrResult(eventPayload.data);
                setPipelineStage(1);
                setLoading("Analyzing characters...");
            } else if (eventPayload.event === "character_identified") {
                setCharacterIdResult(eventPayload.data);
            } else if (eventPayload.event === "character_confirm_needed") {
                setConfirmNeeded(eventPayload.data);
                setLoading("Waiting for user confirmation...");
            } else if (eventPayload.event === "voice_profile_loaded") {
                const { bubble_id, ...rest } = eventPayload.data;
                setVoiceProfiles(prev => ({ ...prev, [bubble_id]: rest }));
            } else if (eventPayload.event === "context_complete") {
                const { bubble_id, ...rest } = eventPayload.data;
                setContextResults(prev => ({ ...prev, [bubble_id]: rest }));
                setPipelineStage(2);
                setLoading(`Analyzing bubble ${bubble_id}...`);
            } else if (eventPayload.event === "translation_complete") {
                const { bubble_id, ...rest } = eventPayload.data;
                setTranslationResults(prev => ({ ...prev, [bubble_id]: rest }));
                setPipelineStage(3);
                setLoading(null);
            } else if (eventPayload.event === "glossary_warnings") {
                // This would need a bubble_id too if sent separately, 
                // but currently it's handled inside translation_complete in my Fix 1 server change.
            } else if (eventPayload.event === "pipeline_complete") {
                setLoading(null);
            }
          }
        }
      }
    } catch (err) {
      setError(err.message || "Pipeline streaming error.");
      setLoading(null);
    }
  };

  return (
    <>
      <style>{css}</style>
      <div className="app">
        <header>
          <div className="header-left">
            <div className="logo">
              Manga<br />
              <span className="logo-line2">Lens</span>
            </div>
            <div className="header-sub">High-Fidelity 3-Stage Pipeline</div>
          </div>
          <div className="header-right">
          </div>
        </header>

        <PipelineTrack stage={pipelineStage} />

        <div className="main-grid">
          <div className="left-panel">
            <div
              className={`upload-zone ${drag ? "drag" : ""}`}
              onDragOver={e => { e.preventDefault(); setDrag(true); }}
              onDragLeave={() => setDrag(false)}
              onDrop={e => { e.preventDefault(); setDrag(false); handleFile(e.dataTransfer.files[0]); }}
            >
              {characterIdResult && (
                  <div className="char-badge-container" onClick={(e) => { e.stopPropagation(); setShowCues(!showCues); }}>
                      <div style={{fontWeight: 900}}>{characterIdResult.name_english} · {characterIdResult.series}</div>
                      <div style={{fontSize: '0.5rem', opacity: 0.7}}>CONFIDENCE: {characterIdResult.confidence}% {showCues ? '▲' : '▼'}</div>
                      {showCues && characterIdResult.visual_cues && (
                          <div style={{marginTop: 8, display: 'flex', flexWrap: 'wrap', gap: 4}}>
                              {characterIdResult.visual_cues.map(cue => (
                                  <span key={cue} style={{fontFamily: 'Space Mono', fontSize: '0.5rem', background: 'var(--black)', color: 'var(--white)', padding: '2px 4px'}}>[ {cue} ]</span>
                              ))}
                          </div>
                      )}
                  </div>
              )}
              
              {confirmNeeded && (
                  <div className="confirm-overlay" onClick={e=>e.stopPropagation()}>
                      <div className="confirm-title">⚠ Character Confirm Needed</div>
                      {confirmNeeded.candidates?.map((c, i) => (
                          <div key={i} className={`confirm-card ${selectedCandidate === c.name_english ? 'selected' : ''}`} onClick={()=>setSelectedCandidate(c.name_english)}>
                              <strong style={{fontSize: "0.75rem", fontFamily: "Archivo Black"}}>{c.name_english} ({c.confidence}%)</strong><br/>
                              Series: {c.series}
                          </div>
                      ))}
                      <div style={{fontFamily: "'Archivo Black'", fontSize: "0.6rem", marginTop: 10, marginBottom: 5}}>OR ENTER MANUALLY:</div>
                      <input className="confirm-input" placeholder="Character Name" value={confirmInput} onChange={e=>setConfirmInput(e.target.value)} />
                      <button className="confirm-btn" onClick={() => confirmCharacter(confirmInput || selectedCandidate || "unknown", "")}>Confirm & Continue</button>
                      <button className="skip-btn" onClick={() => confirmCharacter(null, "")}>Skip — translate without voice profile</button>
                  </div>
              )}
              
              {imagePreview
                ? <>
                    <img src={imagePreview} alt="panel" />
                    <div className="img-swap" onClick={() => fileRef.current.click()}>↺ Change Image</div>
                  </>
                : <div className="upload-inner" onClick={() => fileRef.current.click()}>
                    <span className="upload-cross">+</span>
                    <div className="upload-label">Upload Manga Panel</div>
                    <div className="upload-sub">drop image or click to browse</div>
                  </div>
              }
            </div>
            <input ref={fileRef} type="file" accept="image/*" style={{ display: "none" }} onChange={e => handleFile(e.target.files[0])} />

            <button className={`run-btn ${loading ? "running" : ""}`} onClick={runPipeline} disabled={!canRun || confirmNeeded}>
              {loading ? <><div className="spinner" /> Processing...</> : "▶  Run Pipeline"}
            </button>

            <div className="presets-label">Demo Presets — JJK</div>
            {PRESETS.map(p => (
              <button key={p.text} className={`preset-btn ${presetText === p.text ? "selected" : ""}`} onClick={() => selectPreset(p)}>
                <span className="preset-jp">{p.label}</span>
                <span className="preset-tag">{p.hint}</span>
              </button>
            ))}
          </div>

          <div className="right-panel">
            {error && <div className="error-row">{error} {error.includes("OCR") && "Check image quality/orientation."}</div>}

            {!ocrResult && !loading && !error && (
              <div className="empty-state">
                <div className="empty-big">Select<br />a preset</div>
                <div className="empty-sub">or upload a panel → run pipeline</div>
              </div>
            )}

            {loading && !ocrResult && !error && <LoadingRow text={loading} />}
            {ocrResult && <OCRCard data={ocrResult} />}

            {ocrResult?.bubbles?.map((bubble, idx) => {
                const b_id = bubble.id || bubble.reading_order;
                const ctx = contextResults[b_id];
                const trans = translationResults[b_id];
                const voice = voiceProfiles[b_id];
                
                return (
                    <div key={b_id} style={{borderLeft: '5px solid var(--black)', marginBottom: 20}}>
                        <div style={{background: 'var(--black)', color: 'var(--white)', padding: '4px 12px', fontFamily: 'Archivo Black', fontSize: '0.6rem', letterSpacing: '0.1em'}}>
                            BUBBLE {idx + 1} · {bubble.text}
                        </div>
                        
                        {!ctx && loading && <LoadingRow text={`Analyzing context for bubble ${idx + 1}...`} />}
                        {ctx && <ContextCard data={ctx} voiceProfile={voice} />}
                        
                        {!trans && loading && ctx && <LoadingRow text={`Translating bubble ${idx + 1}...`} />}
                        {trans && <TranslationCard data={trans} />}
                    </div>
                );
            })}
          </div>
        </div>
      </div>
    </>
  );
}

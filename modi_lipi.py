"""
Modi Lipi Translator
Standalone app — upload Modi script images or PDFs → Marathi or English
"""
import streamlit as st
import base64, json, re

st.set_page_config(page_title="Modi Lipi Translator", page_icon="📜", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=Space+Grotesk:wght@500;600;700&display=swap');
html,body,[class*="css"]{font-family:'Space Grotesk',sans-serif;}
.header{background:linear-gradient(135deg,#0d0800,#1a0f00,#0d0800);padding:1.4rem 2rem;
  border-radius:12px;margin-bottom:1.2rem;border:1px solid #7c3a00;}
.header h1{color:#fde68a;margin:0;font-size:1.8rem;font-weight:700;letter-spacing:-.5px;}
.header p{color:#d97706;margin:.2rem 0 0;font-size:.8rem;font-family:'IBM Plex Mono',monospace;}
.card{background:#1a0f00;border-radius:8px;padding:.85rem 1.1rem;margin-bottom:.6rem;border-left:3px solid #7c3a00;}
.card-amber{border-left-color:#d97706;}
.card-green{border-left-color:#22c55e;}
.card-red{border-left-color:#ef4444;}
textarea{font-family:'IBM Plex Mono',monospace!important;font-size:13px!important;line-height:1.7!important;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="header">
  <h1>📜 Modi Lipi Translator</h1>
  <p>मोडी लिपी · AI-POWERED OCR & TRANSLATION · IMAGES & PDFs</p>
</div>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Setup")
    _sec = st.secrets.get("GOOGLE_API_KEY", "") if hasattr(st, "secrets") else ""
    if _sec:
        api_key = _sec
    else:
        api_key = st.text_input("Gemini API Key", type="password", placeholder="AIza...")

    st.markdown("---")
    st.markdown("### 🌐 Output Language")
    out_lang = st.radio(
        "Translate to:",
        ["Marathi (Devanagari)", "English"],
        key="out_lang_radio",
    )
    lang = "Marathi" if out_lang.startswith("Marathi") else "English"

    st.markdown("---")
    st.markdown("### 📂 Upload Files")
    uploaded = st.file_uploader(
        "JPG · PNG · TIFF · PDF",
        type=["jpg", "jpeg", "png", "tiff", "tif", "pdf"],
        accept_multiple_files=True,
        key="modi_uploader",
    )
    if uploaded:
        for f in uploaded:
            st.markdown(f"<small style='color:#92400e'>📄 {f.name}</small>", unsafe_allow_html=True)

    st.markdown("---")
    st.caption("Modi Lipi Translator · Powered by Gemini Vision")

if not api_key:
    st.info("👈 Enter your Gemini API Key in the sidebar to begin.")
    st.stop()

if not uploaded:
    st.markdown("""
    <div style="background:#1a0f00;border:1px dashed #7c3a00;border-radius:12px;
         padding:3.5rem;text-align:center;margin-top:1rem;">
      <div style="font-size:2.5rem;margin-bottom:.8rem">📜 → 🔤</div>
      <div style="color:#d97706;font-size:.9rem;line-height:1.7">
        Upload Modi Lipi images or scanned PDFs in the sidebar.<br/>
        AI will read each page and translate to <strong>Marathi</strong> or <strong>English</strong>.
      </div>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# ── Helpers ───────────────────────────────────────────────────────────────────
def pdf_to_images(pdf_bytes):
    import fitz
    doc   = fitz.open(stream=pdf_bytes, filetype="pdf")
    pages = []
    for i, page in enumerate(doc):
        mat = fitz.Matrix(2.0, 2.0)   # 2× = ~144dpi, good for handwriting
        pix = page.get_pixmap(matrix=mat, alpha=False)
        pages.append((f"Page {i+1}", pix.tobytes("png"), "image/png"))
    doc.close()
    return pages

def transcribe_modi(image_bytes, mime_type, language, key):
    from google import genai as gai
    from google.genai import types as gtypes

    client = gai.Client(api_key=key)

    if language == "Marathi":
        lang_instruction = (
            "Transcribe this text into modern Marathi written in Devanagari script. "
            "Preserve the original meaning faithfully. "
            "Output only the Marathi Devanagari text — no transliteration, no English, no explanation."
        )
    else:
        lang_instruction = (
            "Transcribe the Modi script and translate it into clear, modern English. "
            "Output only the English translation — no Modi, no Marathi, no explanation."
        )

    prompt = (
        "This image contains handwritten text in Modi Lipi (मोडी लिपी), "
        "a cursive script historically used for Marathi administrative records, "
        "land documents, 7/12 extracts, and village accounts in Maharashtra, India. "
        f"{lang_instruction}"
    )

    response = client.models.generate_content(
        model="gemini-2.5-pro",
        contents=[
            gtypes.Part.from_bytes(data=image_bytes, mime_type=mime_type),
            prompt,
        ],
    )
    return response.text.strip()

# ── Collect all pages ─────────────────────────────────────────────────────────
all_pages = []
for f in uploaded:
    raw = f.read()
    if f.name.lower().endswith(".pdf"):
        try:
            pages = pdf_to_images(raw)
            for label, img_bytes, mime in pages:
                all_pages.append((f"{f.name} · {label}", img_bytes, mime))
        except Exception as e:
            st.error(f"Could not render PDF '{f.name}': {e}")
    else:
        mime = "image/png" if f.name.lower().endswith(".png") else "image/jpeg"
        all_pages.append((f.name, raw, mime))

st.markdown(f"""
<div class="card card-amber">
  <strong style="color:#fbbf24">{len(all_pages)} page(s) ready</strong>
  <span style="color:#92400e;font-size:.85rem"> · Output: <strong style="color:#fde68a">{lang}</strong>
  · Click Translate to begin</span>
</div>
""", unsafe_allow_html=True)

# ── Disclaimer ────────────────────────────────────────────────────────────────
st.markdown("""
<div class="card" style="border-left-color:#ef4444">
  <small style="color:#fca5a5">
    ⚠️ <strong>Legal disclaimer:</strong> AI transcription of historical scripts may contain errors.
    Always verify with a qualified Modi Lipi expert before using output for legal or official purposes.
  </small>
</div>
""", unsafe_allow_html=True)

# ── Translate button ──────────────────────────────────────────────────────────
if st.button("🔍 Translate All Pages", type="primary"):
    results = []
    prog = st.progress(0, text="Starting…")
    for i, (label, img_bytes, mime) in enumerate(all_pages):
        prog.progress((i) / len(all_pages), text=f"🧠 Reading {label}…")
        try:
            text = transcribe_modi(img_bytes, mime, lang, api_key)
        except Exception as e:
            text = f"[Translation error: {e}]"
        results.append({"label": label, "img_bytes": img_bytes, "text": text})
    prog.progress(1.0, text="✅ Done")
    st.session_state["modi_results"] = results
    st.session_state["modi_lang"]    = lang
    prog.empty()

# ── Results ───────────────────────────────────────────────────────────────────
if st.session_state.get("modi_results"):
    results   = st.session_state["modi_results"]
    done_lang = st.session_state.get("modi_lang", "")

    st.markdown(f"### 🔤 Translations &nbsp;·&nbsp; <span style='color:#d97706;font-size:.85rem'>{done_lang}</span>",
                unsafe_allow_html=True)
    st.caption("Transcriptions are editable — correct any errors before downloading.")
    st.markdown("---")

    edited_texts = []
    for i, r in enumerate(results):
        with st.expander(f"📄 {r['label']}", expanded=True):
            col_img, col_txt = st.columns([1, 1], gap="large")
            with col_img:
                st.markdown("<small style='color:#92400e'>Original</small>", unsafe_allow_html=True)
                st.image(r["img_bytes"], use_column_width=True)
            with col_txt:
                st.markdown(f"<small style='color:#92400e'>{done_lang} Translation</small>", unsafe_allow_html=True)
                edited = st.text_area(
                    label="translation",
                    label_visibility="collapsed",
                    value=r["text"],
                    height=400,
                    key=f"edit_{i}",
                )
                edited_texts.append({"label": r["label"], "text": edited})

    # ── Download ──
    st.markdown("---")
    dl = f"Modi Lipi Translation · {done_lang}\n{'=' * 60}\n\n"
    for et in edited_texts:
        dl += f"[ {et['label']} ]\n\n{et['text']}\n\n{'-' * 60}\n\n"

    c1, c2 = st.columns(2)
    with c1:
        st.download_button(
            "⬇️ Download as .txt",
            data=dl.encode("utf-8"),
            file_name="modi_translation.txt",
            mime="text/plain",
            use_container_width=True,
        )
    with c2:
        st.download_button(
            "⬇️ Download as JSON",
            data=json.dumps(edited_texts, indent=2, ensure_ascii=False).encode("utf-8"),
            file_name="modi_translation.json",
            mime="application/json",
            use_container_width=True,
        )

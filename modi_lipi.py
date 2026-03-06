"""
Modi Lipi Translator — Dual Engine
Engine A: Gemini Vision  (cloud · Streamlit-ready · no GPU needed)
Engine B: MoScNet        (local · GPU required · best accuracy)
"""
import streamlit as st
import json, io
from PIL import Image

st.set_page_config(page_title="Modi Lipi Translator", page_icon="📜", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=Space+Grotesk:wght@500;600;700&display=swap');
html,body,[class*="css"]{font-family:'Space Grotesk',sans-serif;}
.header{background:linear-gradient(135deg,#0d0800,#1a0f00,#0d0800);padding:1.4rem 2rem;
  border-radius:12px;margin-bottom:1.2rem;border:1px solid #7c3a00;}
.header h1{color:#fde68a;margin:0;font-size:1.8rem;font-weight:700;}
.header p{color:#d97706;margin:.2rem 0 0;font-size:.8rem;font-family:'IBM Plex Mono',monospace;}
.card{background:#1a0f00;border-radius:8px;padding:.85rem 1.1rem;
  margin-bottom:.6rem;border-left:3px solid #7c3a00;}
.card-amber{border-left-color:#d97706;}
.card-green{border-left-color:#22c55e;}
.card-red{border-left-color:#ef4444;}
.card-blue{border-left-color:#3b82f6;}
.engine-badge{display:inline-block;padding:2px 10px;border-radius:12px;
  font-size:11px;font-family:'IBM Plex Mono',monospace;font-weight:600;}
textarea{font-family:'IBM Plex Mono',monospace!important;font-size:13px!important;line-height:1.7!important;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="header">
  <h1>📜 Modi Lipi Translator</h1>
  <p>मोडी लिपी · DUAL ENGINE: GEMINI VISION + MoScNet · IMAGES & PDFs</p>
</div>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("### ⚙️ Engine")
    engine = st.radio(
        "Select transliteration engine:",
        ["🌐 Gemini Vision  (cloud)", "🔬 MoScNet  (local / GPU)"],
        key="engine_select",
    )
    use_moscnet = engine.startswith("🔬")

    st.markdown("---")

    # ── Engine A: Gemini ──────────────────────────────────────────────────────
    if not use_moscnet:
        st.markdown("### 🔑 Gemini API Key")
        _sec = st.secrets.get("GOOGLE_API_KEY", "") if hasattr(st, "secrets") else ""
        if _sec:
            gemini_key = _sec
        else:
            gemini_key = st.text_input("Gemini API Key", type="password", placeholder="AIza...")

        st.markdown("""
        <div class="card card-green" style="margin-top:.5rem">
          <small style="color:#86efac">
            ✅ <strong>Streamlit Cloud ready</strong><br/>
            No GPU needed · Fast · Uses Gemini 2.5 Pro Vision
          </small>
        </div>
        """, unsafe_allow_html=True)

    # ── Engine B: MoScNet ─────────────────────────────────────────────────────
    else:
        gemini_key = ""
        st.markdown("### 🤗 HuggingFace Token")
        st.markdown("""
        <div class="card card-amber">
          <small style="color:#fbbf24">
            ⚠️ Gemma 3 12B is a <strong>gated model</strong>.<br/>
            Before running, accept terms on HuggingFace for:<br/>
            • <code>google/gemma-3-12b-it</code><br/>
            • <code>historyHulk/ModiTrans-12B-Gemma-Teacher</code>
          </small>
        </div>
        """, unsafe_allow_html=True)
        hf_token = st.text_input("HuggingFace Token", type="password", placeholder="hf_...")

        st.markdown("""
        <div class="card card-red">
          <small style="color:#fca5a5">
            🖥️ <strong>GPU Required</strong><br/>
            MoScNet Teacher = 12B params<br/>
            Min VRAM: ~24 GB (A100 / H100)<br/>
            ❌ Not suitable for Streamlit Cloud free tier
          </small>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="card card-blue">
          <small style="color:#93c5fd">
            ℹ️ Output is <strong>Devanagari (Marathi)</strong> only.<br/>
            MoScNet transliterates Modi → Devanagari.<br/>
            For English, use Gemini engine after.
          </small>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # ── Output language (Gemini only) ─────────────────────────────────────────
    if not use_moscnet:
        st.markdown("### 🌐 Output Language")
        out_lang = st.radio(
            "Translate to:",
            ["Marathi (Devanagari)", "English"],
            key="out_lang_radio",
        )
        lang = "Marathi" if out_lang.startswith("Marathi") else "English"
    else:
        lang = "Marathi"  # MoScNet is Devanagari only

    st.markdown("---")
    st.markdown("### 📂 Upload Files")
    uploaded = st.file_uploader(
        "JPG · PNG · TIFF · PDF",
        type=["jpg","jpeg","png","tiff","tif","pdf"],
        accept_multiple_files=True,
        key="modi_uploader",
    )
    if uploaded:
        for f in uploaded:
            st.markdown(f"<small style='color:#92400e'>📄 {f.name}</small>",
                        unsafe_allow_html=True)
    st.markdown("---")
    engine_label = "MoScNet · IIT Roorkee" if use_moscnet else "Gemini Vision"
    st.caption(f"Modi Lipi Translator · {engine_label}")

# ── set hf_token default if Gemini mode ──────────────────────────────────────
if not use_moscnet:
    hf_token = ""

# ═══════════════════════════════════════════════════════════════════════════════
# GUARDS
# ═══════════════════════════════════════════════════════════════════════════════
if not use_moscnet and not gemini_key:
    st.info("👈 Enter your Gemini API Key to begin."); st.stop()
if use_moscnet and not hf_token:
    st.info("👈 Enter your HuggingFace token to load MoScNet."); st.stop()
if not uploaded:
    st.markdown("""
    <div style="background:#1a0f00;border:1px dashed #7c3a00;border-radius:12px;
         padding:3.5rem;text-align:center;margin-top:1rem;">
      <div style="font-size:2.5rem;margin-bottom:.8rem">📜 → 🔤</div>
      <div style="color:#d97706;font-size:.9rem;line-height:1.7">
        Upload Modi Lipi images or scanned PDFs in the sidebar.<br/>
        AI will read each page and translate to
        <strong>Marathi (Devanagari)</strong> or <strong>English</strong>.
      </div>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# ═══════════════════════════════════════════════════════════════════════════════
# HELPER — PDF → images
# ═══════════════════════════════════════════════════════════════════════════════
def pdf_to_images(pdf_bytes):
    import fitz
    doc   = fitz.open(stream=pdf_bytes, filetype="pdf")
    pages = []
    for i, page in enumerate(doc):
        mat = fitz.Matrix(2.0, 2.0)
        pix = page.get_pixmap(matrix=mat, alpha=False)
        pages.append((f"Page {i+1}", pix.tobytes("png"), "image/png"))
    doc.close()
    return pages

# ═══════════════════════════════════════════════════════════════════════════════
# ENGINE A — Gemini Vision
# ═══════════════════════════════════════════════════════════════════════════════
def transcribe_gemini(image_bytes, mime_type, language, key):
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

# ═══════════════════════════════════════════════════════════════════════════════
# ENGINE B — MoScNet (Gemma-3-12B + LoRA adapter)
# ═══════════════════════════════════════════════════════════════════════════════
@st.cache_resource(show_spinner=False)
def load_moscnet(token):
    """Load base model + LoRA adapter. Cached — loads only once per session."""
    import torch
    from transformers import AutoProcessor, AutoModelForImageTextToText
    from peft import PeftModel

    model_id        = "google/gemma-3-12b-it"
    peft_model_path = "historyHulk/ModiTrans-12B-Gemma-Teacher"

    device = "cuda:0" if torch.cuda.is_available() else "cpu"
    dtype  = torch.bfloat16 if torch.cuda.is_available() else torch.float32

    if device == "cpu":
        st.warning("⚠️ No CUDA GPU detected — MoScNet will run very slowly on CPU.")

    processor = AutoProcessor.from_pretrained(model_id, token=token)

    base = AutoModelForImageTextToText.from_pretrained(
        model_id, torch_dtype=dtype, device_map=device, token=token,
    )
    model = PeftModel.from_pretrained(
        base, peft_model_path, device_map=device, torch_dtype=dtype, token=token,
    )
    model.eval()
    return model, processor, device, dtype


def transcribe_moscnet(image_bytes, model, processor, device, dtype):
    import torch

    # Paper spec: RGB, resize to 1024×512
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB").resize((1024, 512))

    messages = [
        {
            "role": "user",
            "content": [
                {"type": "image", "image": image},
                {"type": "text",
                 "text": "Translitrate the following Modi script to Devnagri script."},
            ],
        },
        {
            "role": "assistant",
            "content": [{"type": "text"}],
        },
    ]

    inputs = processor.apply_chat_template(
        messages, add_generation_prompt=True, tokenize=True,
        return_dict=True, return_tensors="pt",
    ).to(device, dtype=dtype)

    input_len    = inputs["input_ids"].shape[-1]
    pixel_values = inputs["pixel_values"].to(dtype=dtype, device=device)

    with torch.no_grad():
        output_ids = model.generate(
            input_ids      = inputs["input_ids"],
            attention_mask = inputs["attention_mask"],
            pixel_values   = pixel_values,
            max_new_tokens = 512,
            do_sample      = False,
        )

    generated = output_ids[0][input_len:]
    return processor.decode(generated, skip_special_tokens=True).strip()

# ═══════════════════════════════════════════════════════════════════════════════
# COLLECT PAGES
# ═══════════════════════════════════════════════════════════════════════════════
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

# ── Status strip ──────────────────────────────────────────────────────────────
engine_color = "#3b82f6" if use_moscnet else "#22c55e"
engine_name  = "MoScNet · IIT Roorkee" if use_moscnet else "Gemini 2.5 Pro Vision"
engine_note  = "Devanagari output only" if use_moscnet else f"Output: {lang}"

st.markdown(f"""
<div class="card" style="border-left-color:{engine_color}">
  <strong style="color:#e2e8f0">{len(all_pages)} page(s) ready</strong>
  &nbsp;·&nbsp;
  <span class="engine-badge"
    style="background:{engine_color}22;color:{engine_color};border:1px solid {engine_color}44">
    {engine_name}
  </span>
  &nbsp;·&nbsp;
  <small style="color:#64748b">{engine_note}</small>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="card card-red">
  <small style="color:#fca5a5">
    ⚠️ <strong>Legal disclaimer:</strong> AI transliteration may contain errors.
    Always verify with a qualified Modi Lipi expert before using for legal or official purposes.
  </small>
</div>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# LOAD MoScNet — once, cached
# ═══════════════════════════════════════════════════════════════════════════════
moscnet_model = moscnet_processor = moscnet_device = moscnet_dtype = None

if use_moscnet:
    with st.spinner("🔬 Loading MoScNet (12B — first load takes several minutes)…"):
        try:
            moscnet_model, moscnet_processor, moscnet_device, moscnet_dtype = \
                load_moscnet(hf_token)
            st.success("✅ MoScNet loaded.")
        except Exception as e:
            st.error(f"Failed to load MoScNet: {e}")
            st.markdown("""
            **Checklist:**
            - Accepted terms for `google/gemma-3-12b-it` on HuggingFace
            - Accepted terms for `historyHulk/ModiTrans-12B-Gemma-Teacher` on HuggingFace
            - HF token has `read` permission
            - Sufficient GPU VRAM (~24 GB)
            """)
            st.stop()

# ═══════════════════════════════════════════════════════════════════════════════
# TRANSLATE
# ═══════════════════════════════════════════════════════════════════════════════
if st.button("🔍 Translate All Pages", type="primary"):
    results = []
    prog = st.progress(0, text="Starting…")

    for i, (label, img_bytes, mime) in enumerate(all_pages):
        prog.progress(i / len(all_pages), text=f"🧠 Reading {label}…")
        try:
            if use_moscnet:
                text = transcribe_moscnet(
                    img_bytes,
                    moscnet_model, moscnet_processor, moscnet_device, moscnet_dtype,
                )
            else:
                text = transcribe_gemini(img_bytes, mime, lang, gemini_key)
        except Exception as e:
            text = f"[Error: {e}]"

        results.append({"label": label, "img_bytes": img_bytes, "text": text})

    prog.progress(1.0, text="✅ Done")
    st.session_state["modi_results"] = results
    st.session_state["modi_lang"]    = lang
    st.session_state["modi_engine"]  = engine_name
    prog.empty()

# ═══════════════════════════════════════════════════════════════════════════════
# RESULTS
# ═══════════════════════════════════════════════════════════════════════════════
if st.session_state.get("modi_results"):
    results   = st.session_state["modi_results"]
    done_lang = st.session_state.get("modi_lang", "")
    done_eng  = st.session_state.get("modi_engine", "")

    st.markdown(
        f"### 🔤 Translations &nbsp;·&nbsp; "
        f"<span style='color:#d97706;font-size:.85rem'>{done_lang}</span>"
        f"&nbsp;·&nbsp;<span style='color:#64748b;font-size:.8rem'>via {done_eng}</span>",
        unsafe_allow_html=True,
    )
    st.caption("Transcriptions are editable — correct any errors before downloading.")
    st.markdown("---")

    edited_texts = []
    for i, r in enumerate(results):
        with st.expander(f"📄 {r['label']}", expanded=True):
            col_img, col_txt = st.columns([1, 1], gap="large")
            with col_img:
                st.markdown("<small style='color:#92400e'>Original</small>",
                            unsafe_allow_html=True)
                st.image(r["img_bytes"], use_column_width=True)
            with col_txt:
                st.markdown(
                    f"<small style='color:#92400e'>{done_lang} · {done_eng}</small>",
                    unsafe_allow_html=True,
                )
                edited = st.text_area(
                    label="translation",
                    label_visibility="collapsed",
                    value=r["text"],
                    height=400,
                    key=f"edit_{i}",
                )
                edited_texts.append({"label": r["label"], "text": edited})

    st.markdown("---")
    dl_txt = f"Modi Lipi Translation · {done_lang} · {done_eng}\n{'='*60}\n\n"
    for et in edited_texts:
        dl_txt += f"[ {et['label']} ]\n\n{et['text']}\n\n{'-'*60}\n\n"

    c1, c2 = st.columns(2)
    with c1:
        st.download_button(
            "⬇️ Download as .txt",
            data=dl_txt.encode("utf-8"),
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

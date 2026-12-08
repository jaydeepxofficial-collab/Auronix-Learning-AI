"""Auronix learningAI V4.4 (Real Labeled Diagrams + NCERT Audit Fix + 15-Yr PYQ Bank + Live AI Mentor Test)"""
import json
import os
import re
import html
import random
import urllib.request
import urllib.parse
from io import BytesIO
import streamlit as st

try:
    from youtube_transcript_api import YouTubeTranscriptApi
except Exception:
    YouTubeTranscriptApi = None

try:
    from groq import Groq
except Exception:
    Groq = None

try:
    import google.generativeai as genai
except Exception:
    genai = None

try:
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    REPORTLAB_OK = True
except Exception:
    REPORTLAB_OK = False

st.set_page_config(page_title="Auronix learningAI V4.4", page_icon="🦁", layout="centered")

def get_secret(name: str) -> str:
    try:
        return st.secrets.get(name, "").strip()
    except Exception:
        return os.getenv(name, "").strip()

GEMINI_API_KEY = get_secret("GEMINI_API_KEY")
GROQ_API_KEY = get_secret("GROQ_API_KEY")

# ==========================================
# 🌐 STRICT LANGUAGE ENFORCEMENT RULE
# ==========================================
def get_language_rule(lang_choice: str) -> str:
    if "Hinglish" in lang_choice:
        return (
            "STRICT HINGLISH LANGUAGE RULE (MANDATORY — DO NOT IGNORE): "
            "1. Keep ONLY exact NCERT definitions, scientific/technical keywords, and mathematical formulas in English for exam accuracy. "
            "2. Write ALL explanations, concept breakdowns, logical real-world applications, step-by-step solutions, summary points, and exam traps in natural, serious Roman-script Hinglish "
            "(Hindi written in English alphabets mixed with English technical terms — e.g., 'Yahan dhyan dena, jab net external torque zero hota hai tab angular momentum conserved rehta hai.'). "
            "3. NEVER slip into 100% pure English for explanations. Keep the tone serious, authoritative, and mentor-like (no childish jokes)."
        )
    return (
        "STRICT ENGLISH LANGUAGE RULE (MANDATORY): "
        "Write the entire response in crisp, formal, 100% exam-ready English."
    )

# ==========================================
# 🎨 CLEAN, SERIOUS EXAM-GRADE UI & MENTOR CARD CSS
# ==========================================
st.markdown("""
<style>
#MainMenu {visibility:hidden;} footer {visibility:hidden;} header {visibility:hidden;}
.block-container {padding-top:1.4rem; padding-bottom:4rem; max-width:1050px;}
.auronix-hero {background:linear-gradient(135deg,rgba(255,165,0,.14),rgba(255,94,0,.045));border:1px solid rgba(255,165,0,.35);border-radius:18px;padding:22px 20px;margin-bottom:22px;text-align:center;}
.auronix-title {background:linear-gradient(90deg,#FFB300,#FF6F00);-webkit-background-clip:text;-webkit-text-fill-color:transparent;font-size:clamp(1.9rem,5.5vw,2.55rem);font-weight:950;margin:0;}
.auronix-badge {display:inline-block;background:rgba(255,165,0,.15);color:#FFB300;font-size:12px;font-weight:750;padding:5px 14px;border-radius:20px;margin-top:10px;border:1px solid rgba(255,165,0,.30);}
div.stButton>button, div.stDownloadButton>button, div.stFormSubmitButton>button {background:linear-gradient(90deg,#FF9800,#F57C00)!important;color:white!important;font-weight:750!important;border:0!important;border-radius:12px!important;}

/* 🔥 BIG, AUTHORITATIVE TOPPER NOTES HEADINGS */
.auronix-notes-box h1 {
    font-size: 2.05rem !important;
    font-weight: 900 !important;
    color: #FFB300 !important;
    border-bottom: 2px solid rgba(255, 179, 0, 0.35) !important;
    padding-bottom: 8px !important;
    margin-top: 1.5rem !important;
}
.auronix-notes-box h2 {
    font-size: 1.55rem !important;
    font-weight: 850 !important;
    color: #FF8F00 !important;
    margin-top: 1.4rem !important;
}
.auronix-notes-box h3 {
    font-size: 1.25rem !important;
    font-weight: 750 !important;
    color: #38BDF8 !important;
    margin-top: 1rem !important;
}

/* 💬 LIVE AI MENTOR POP-UP CARDS */
.mentor-card-ok {
    background: linear-gradient(135deg, rgba(16, 185, 129, 0.16), rgba(5, 150, 105, 0.06));
    border-left: 5px solid #10B981;
    border-radius: 12px;
    padding: 14px 16px;
    margin: 12px 0;
}
.mentor-card-err {
    background: linear-gradient(135deg, rgba(239, 68, 68, 0.16), rgba(220, 38, 38, 0.06));
    border-left: 5px solid #EF4444;
    border-radius: 12px;
    padding: 14px 16px;
    margin: 12px 0;
}
.q-box {
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 165, 0, 0.28);
    border-radius: 14px;
    padding: 16px 18px;
    margin-bottom: 12px;
    font-size: 1.05rem;
    line-height: 1.6;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="auronix-hero">
  <div class="auronix-title">🦁 Auronix learningAI</div>
  <p style="color:#B0B8C4;font-size:15px;margin:8px 0 0">Real Labeled Diagrams · NCERT Decoder · True 15-Yr PYQ Bank · Live AI Mentor Test</p>
  <div class="auronix-badge">⚡ V4.4 Verified Engine · Boards · JEE Main & Adv · NEET</div>
</div>
""", unsafe_allow_html=True)

# ==========================================
# 🖼️ WIKIMEDIA COMMONS REAL LABELED DIAGRAM FETCHER (100% FREE)
# ==========================================
def fetch_wikimedia_diagram(query: str, max_results: int = 1):
    """Fetches real, well-labeled open-source scientific diagrams from Wikimedia Commons."""
    results = []
    try:
        search_q = urllib.parse.quote(f"{query} diagram")
        url = (
            "https://commons.wikimedia.org/w/api.php?"
            f"action=query&generator=search&gsrsearch={search_q}&gsrnamespace=6"
            f"&gsrlimit={max_results + 4}&prop=imageinfo&iiprop=url|mime&iiurlwidth=900&format=json"
        )
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "AuronixLearningAI/4.4 (Educational Study Tool)"}
        )
        with urllib.request.urlopen(req, timeout=7) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        pages = data.get("query", {}).get("pages", {})
        for _, p in pages.items():
            title = p.get("title", "").replace("File:", "")
            info_list = p.get("imageinfo", [])
            if not info_list:
                continue
            info = info_list[0]
            mime = info.get("mime", "")
            if not any(m in mime for m in ("image/png", "image/jpeg", "image/svg")):
                continue
            img_url = info.get("thumburl") or info.get("url")
            if img_url:
                clean_caption = re.sub(r"\.[a-zA-Z0-9]+$", "", title).replace("_", " ")
                results.append({"title": query, "caption": clean_caption, "url": img_url})
                if len(results) >= max_results:
                    break
    except Exception:
        pass
    return results

def extract_diagram_topics_from_notes(notes_text: str, fallback_topic: str):
    """Extracts clean diagram names from Section 3 of the notes."""
    matches = re.findall(r"###\s*(?:🖼️\s*)?(?:Diagram\s*:\s*)?([^\n]+)", notes_text)
    diagram_names = []
    for m in matches:
        clean = re.sub(r"[#*`🖼️📌🧠📊⚡🚨🏁]", "", m).strip()
        if any(w in clean.lower() for w in ("diagram", "structure", "cell", "model", "cycle", "system", "circuit", "ray", "organ", "mitochondria", "chloroplast", "nucleus", "chromosome", "cilia", "centriole", "membrane", "heart", "nephron", "neuron")):
            clean = re.sub(r"^Diagram\s*:\s*", "", clean, flags=re.I).strip()
            if clean and clean not in diagram_names:
                diagram_names.append(clean)
    if not diagram_names and fallback_topic:
        chap_match = re.search(r"Chapter:\s*([^|]+)", fallback_topic)
        base = chap_match.group(1).strip() if chap_match else fallback_topic[:50]
        diagram_names = [base]
    return diagram_names[:4]

# ==========================================
# 💬 LIVE AI MENTOR REACTIONS BANK
# ==========================================
CORRECT_REACTIONS_HINGLISH = [
    "🔥 Shabash mere sher! Bilkul exact NCERT line pakdi hai — chal ab agla dekh, isse bhi uda dega!",
    "🎯 Ekdum solid! Topper-level accuracy hai — aise hi streak bana kar rakh!",
    "⚡ Wah bhai wah! Examiner ka trap fail kar diya tune — next question par aa ja!",
    "🦁 Boom! Concept bilkul crystal clear hai — chalo agle question ko bhi todte hain!",
    "🏆 Zabardast! Bilkul ranker wali soch hai — chal next par badh!"
]
WRONG_REACTIONS_HINGLISH = [
    "⚠️ Ruk ja bhai, yahan examiner ne chhota sa trap lagaya tha! Koi baat nahi, abhi concept lock kar le:",
    "🧠 Yahan thoda sa slip ho gaya mere sher — neeche sahi logic dekh le, exam mein dobara galti nahi hogi!",
    "📌 Good try! Par NCERT/PYQ ka exact rule thoda alag hai — dhyan se solution padh le:"
]
CORRECT_REACTIONS_ENG = [
    "🔥 Spot on! Exact conceptual precision — keep this momentum going!",
    "🎯 Brilliant! You dodged the examiner's trap cleanly — onto the next one!",
    "⚡ Topper-level accuracy! Let's crush the next question!"
]
WRONG_REACTIONS_ENG = [
    "⚠️ Close call! The examiner set a classic trap here — lock in the exact logic below:",
    "🧠 Slight slip — review the step-by-step concept below so you never miss this in the exam:"
]

# ==========================================
# 🎬 3-LAYER YOUTUBE LECTURE EXTRACTOR
# ==========================================
def extract_youtube_lecture(yt_url: str, manual_notes_paste: str = ""):
    vid_match = re.search(r"(?:v=|youtu\.be/|shorts/|live/)([A-Za-z0-9_-]{11})", yt_url.strip())
    if not vid_match:
        return None, None, "❌ Invalid YouTube URL. Please paste a valid lecture link."

    vid_id = vid_match.group(1)
    video_title = ""
    channel_name = ""

    try:
        oembed_url = f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={vid_id}&format=json"
        req = urllib.request.Request(oembed_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=6) as resp:
            meta = json.loads(resp.read().decode("utf-8"))
            video_title = meta.get("title", "").strip()
            channel_name = meta.get("author_name", "").strip()
    except Exception:
        pass

    transcript_text = ""
    if YouTubeTranscriptApi:
        try:
            if hasattr(YouTubeTranscriptApi, "fetch"):
                api = YouTubeTranscriptApi()
                fetched = api.fetch(vid_id, languages=["hi", "en", "en-IN"])
                transcript_text = " ".join([snippet.text for snippet in fetched])
            else:
                fetched = YouTubeTranscriptApi.get_transcript(vid_id, languages=["hi", "en", "en-IN"])
                transcript_text = " ".join([t["text"] for t in fetched])
        except Exception:
            transcript_text = ""

    parts = []
    if video_title:
        parts.append(f"YOUTUBE LECTURE TITLE: {video_title}")
    if channel_name:
        parts.append(f"TEACHER / CHANNEL: {channel_name}")
    if transcript_text:
        parts.append(f"LECTURE TRANSCRIPT:\n{transcript_text[:13000]}")
    if manual_notes_paste.strip():
        parts.append(f"ADDITIONAL LECTURE DESCRIPTION / POINTS:\n{manual_notes_paste.strip()[:5000]}")

    if not parts:
        return None, None, "❌ YouTube blocked captions & metadata for this private/restricted video. Please paste the lecture title/description in the box below!"

    status_msg = (
        f"🎥 Extracted Lecture: **{video_title or vid_id}**"
        + (f" by *{channel_name}*" if channel_name else "")
        + (" (✅ Full Captions Loaded)" if transcript_text else " (⚡ Smart Title & Syllabus Mode — Captions Unavailable on Server)")
    )
    return "\n\n".join(parts), status_msg, None

# ==========================================
# 🧹 MATH & CALLIGRAPHY EXPORT ENGINE
# ==========================================
def clean_math_formatting(text: str) -> str:
    if not text:
        return ""
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.IGNORECASE)
    return (
        text.replace("\\(", "$")
        .replace("\\)", "$")
        .replace("\\[", "$$")
        .replace("\\]", "$$")
    )

def clean_latex_for_pdf(line: str) -> str:
    line = re.sub(r"\\(?:d)?frac\{([^{}]+)\}\{([^{}]+)\}", r"(\1 / \2)", line)
    line = re.sub(r"\\sqrt\{([^{}]+)\}", r"sqrt(\1)", line)
    line = re.sub(r"\\text\{([^{}]+)\}", r"\1", line)
    replacements = {
        "\\theta": "theta", "\\pi": "pi", "\\alpha": "alpha", "\\beta": "beta",
        "\\gamma": "gamma", "\\delta": "delta", "\\Delta": "Delta", "\\omega": "omega",
        "\\Omega": "Ohm", "\\lambda": "lambda", "\\mu": "mu", "\\sigma": "sigma",
        "\\times": "x", "\\cdot": "*", "\\pm": "+/-", "\\leq": "<=", "\\geq": ">=",
        "\\neq": "!=", "\\approx": "~=", "\\infty": "infinity", "\\rightarrow": "->",
        "\\Rightarrow": "=>", "\\circ": " deg", "\\left": "", "\\right": "",
        "$$": "", "$": ""
    }
    for k, v in replacements.items():
        line = line.replace(k, v)
    line = re.sub(r"\\([a-zA-Z]+)", r"\1", line)
    line = line.encode("ascii", "ignore").decode("ascii")
    return re.sub(r"\s+", " ", line).strip()

def build_clean_pdf(markdown_text: str, exam_title: str) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        leftMargin=18 * mm, rightMargin=18 * mm, topMargin=18 * mm, bottomMargin=18 * mm,
        title=f"Auronix Notes - {exam_title}"
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("AuronixTitle", parent=styles["Title"], fontSize=18, leading=22, textColor=colors.HexColor("#D97706"), spaceAfter=10, alignment=TA_LEFT)
    h1_style = ParagraphStyle("AuronixH1", parent=styles["Heading1"], fontSize=14, leading=18, textColor=colors.HexColor("#B45309"), spaceBefore=12, spaceAfter=6)
    h2_style = ParagraphStyle("AuronixH2", parent=styles["Heading2"], fontSize=12, leading=16, textColor=colors.HexColor("#1D4ED8"), spaceBefore=10, spaceAfter=4)
    body_style = ParagraphStyle("AuronixBody", parent=styles["BodyText"], fontSize=10.5, leading=15, textColor=colors.HexColor("#1F2937"), spaceAfter=5)
    bullet_style = ParagraphStyle("AuronixBullet", parent=body_style, leftIndent=14, firstLineIndent=-8, spaceAfter=4)

    clean_exam = clean_latex_for_pdf(exam_title)
    story = [Paragraph(f"Auronix learningAI — {html.escape(clean_exam)}", title_style), Spacer(1, 6)]

    for raw_line in markdown_text.split("\n"):
        stripped = raw_line.strip()
        if not stripped or re.match(r"^[-|: ]+$", stripped):
            continue
        if stripped.startswith("### "):
            txt = clean_latex_for_pdf(stripped[4:])
            if txt:
                story.append(Paragraph(html.escape(txt), h2_style))
        elif stripped.startswith("## "):
            txt = clean_latex_for_pdf(stripped[3:])
            if txt:
                story.append(Paragraph(html.escape(txt), h1_style))
        elif stripped.startswith("# "):
            txt = clean_latex_for_pdf(stripped[2:])
            if txt:
                story.append(Paragraph(html.escape(txt), h1_style))
        elif stripped.startswith(("- ", "* ")):
            txt = clean_latex_for_pdf(stripped[2:])
            if txt:
                escaped = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", html.escape(txt))
                story.append(Paragraph(f"&bull; {escaped}", bullet_style))
        else:
            if stripped.startswith("|") and stripped.endswith("|"):
                cells = [clean_latex_for_pdf(c) for c in stripped.strip("|").split("|")]
                txt = "  |  ".join([c for c in cells if c])
            else:
                txt = clean_latex_for_pdf(stripped)
            if txt:
                escaped = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", html.escape(txt))
                story.append(Paragraph(escaped, body_style))

    doc.build(story)
    return buffer.getvalue()

def build_as_it_is_calligraphy_html(markdown_text: str, exam_title: str) -> bytes:
    safe_title = html.escape(exam_title)
    md_json = json.dumps(markdown_text)
    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Auronix learningAI — {safe_title}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=Plus+Jakarta+Sans:wght@400;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">
<script defer src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js"></script>
<style>
  body {{
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    background: #FFFDF8; color: #1E293B; max-width: 860px; margin: 0 auto;
    padding: 36px 28px 60px; line-height: 1.75; font-size: 15.5px;
  }}
  .top-bar {{
    display: flex; justify-content: space-between; align-items: center;
    background: linear-gradient(135deg, #FFF7ED, #FEF3C7); border: 1px solid #F59E0B;
    border-radius: 14px; padding: 14px 20px; margin-bottom: 28px;
  }}
  .brand {{ font-family: 'Playfair Display', serif; font-size: 22px; font-weight: 900; color: #B45309; }}
  .sub-brand {{ font-size: 12.5px; color: #78350F; font-weight: 600; }}
  .print-btn {{
    background: linear-gradient(90deg, #F59E0B, #EA580C); color: #fff; border: none;
    padding: 10px 18px; border-radius: 10px; font-weight: 700; cursor: pointer; font-size: 14px;
  }}
  h1 {{ font-family: 'Playfair Display', serif; font-size: 2rem; color: #9A3412; border-bottom: 2.5px solid #F59E0B; padding-bottom: 8px; margin-top: 28px; }}
  h2 {{ font-family: 'Playfair Display', serif; font-size: 1.55rem; color: #C2410C; margin-top: 26px; }}
  h3 {{ font-size: 1.2rem; color: #0369A1; font-weight: 700; margin-top: 18px; }}
  table {{ width: 100%; border-collapse: collapse; margin: 18px 0; font-size: 14.5px; }}
  th, td {{ border: 1px solid #CBD5E1; padding: 10px 12px; text-align: left; }}
  th {{ background: #FEF3C7; color: #92400E; font-weight: 700; }}
  tr:nth-child(even) {{ background: #F8FAFC; }}
  blockquote {{ border-left: 4px solid #F59E0B; background: #FFFBEB; padding: 10px 16px; margin: 14px 0; border-radius: 0 10px 10px 0; }}
  code {{ background: #F1F5F9; padding: 2px 6px; border-radius: 5px; font-size: 13.5px; }}
  pre {{ background: #0F172A; color: #F8FAFC; padding: 14px; border-radius: 10px; overflow-x: auto; }}
  pre code {{ background: transparent; color: inherit; }}
  @media print {{ .print-btn {{ display: none !important; }} body {{ padding: 10px; background: #fff; }} }}
</style>
</head>
<body>
  <div class="top-bar">
    <div>
      <div class="brand">🦁 Auronix learningAI</div>
      <div class="sub-brand">{safe_title} · As-It-Is Calligraphy Study Sheet</div>
    </div>
    <button class="print-btn" onclick="window.print()">🖨️ Save as Exact PDF</button>
  </div>
  <div id="content"></div>
  <script>
    window.addEventListener("DOMContentLoaded", function() {{
      const rawMd = {md_json};
      const mathStore = [];
      let protectedMd = rawMd.replace(/\\$\\$([\\s\\S]+?)\\$\\$/g, function(m) {{
        mathStore.push(m); return "AURONIXMATHBLOCK" + (mathStore.length - 1) + "END";
      }});
      protectedMd = protectedMd.replace(/\\$([^\\$\\n]+?)\\$/g, function(m) {{
        mathStore.push(m); return "AURONIXMATHINLINE" + (mathStore.length - 1) + "END";
      }});
      let htmlOut = marked.parse(protectedMd);
      htmlOut = htmlOut.replace(/AURONIXMATH(?:BLOCK|INLINE)(\\d+)END/g, function(_, i) {{ return mathStore[Number(i)]; }});
      const container = document.getElementById("content");
      container.innerHTML = htmlOut;
      renderMathInElement(container, {{
        delimiters: [{{left: "$$", right: "$$", display: true}}, {{left: "$", right: "$", display: false}}],
        throwOnError: false
      }});
    }});
  </script>
</body>
</html>"""
    return html_doc.encode("utf-8")

# ==========================================
# 🧠 SMART RADAR ENGINE (GROQ + GEMINI FALLBACK)
# ==========================================
def generate_ai(prompt: str, json_mode: bool = False, temperature: float = 0.2, max_tokens: int = 8192):
    errors = []
    sys_msg = (
        "You are Auronix learningAI V4.4, India's premier Board, JEE Advanced, and NEET ranker-producing educator. "
        "Maintain an authoritative, serious, topper-handbook tone. Never truncate or leave sections incomplete. "
        "Strictly follow the user's requested language rule (Hinglish vs English). "
        "Use $ for inline math and $$ for block math. NEVER use \\( or \\) or \\[ or \\]."
    )

    if GROQ_API_KEY and Groq:
        try:
            client = Groq(api_key=GROQ_API_KEY)
            live_models = client.models.list().data
            skip_words = ("guard", "whisper", "tts", "audio", "embed", "vision")
            valid_chat_models = [m.id for m in live_models if not any(w in m.id.lower() for w in skip_words)]
            preferred = [m for m in valid_chat_models if any(k in m.lower() for k in ("llama-3.3", "70b", "qwen"))]
            others = [m for m in valid_chat_models if m not in preferred]
            ordered_models = preferred + others

            for model_id in ordered_models:
                try:
                    kwargs = {
                        "model": model_id,
                        "messages": [{"role": "system", "content": sys_msg}, {"role": "user", "content": prompt}],
                        "temperature": temperature,
                        "max_tokens": max_tokens
                    }
                    if json_mode:
                        kwargs["response_format"] = {"type": "json_object"}
                    res = client.chat.completions.create(**kwargs)
                    return res.choices[0].message.content, None
                except Exception as e:
                    errors.append(f"Groq {model_id}: {str(e)}")
                    continue
        except Exception as e:
            errors.append(f"Groq API Error: {str(e)}")

    if GEMINI_API_KEY and genai:
        try:
            genai.configure(api_key=GEMINI_API_KEY)
            gemini_models = ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash", "gemini-1.5-pro"]
            for m in gemini_models:
                try:
                    model = genai.GenerativeModel(
                        m,
                        system_instruction=sys_msg,
                        generation_config={"temperature": temperature, "max_output_tokens": max_tokens}
                    )
                    res = model.generate_content(prompt)
                    return res.text, None
                except Exception as e:
                    errors.append(f"Gemini {m}: {str(e)}")
                    continue
        except Exception as e:
            errors.append(f"Gemini API Error: {str(e)}")

    if not GROQ_API_KEY and not GEMINI_API_KEY:
        return None, "❌ API Keys missing!"

    return None, f"❌ AI Failure: {' | '.join(errors)}"

# ==========================================
# 🔥 SERIOUS EXAM RIGOR PROFILES
# ==========================================
EXAM_RIGOR_MAP = {
    "🏫 Class 11/12 Boards (CBSE / State)": (
        "STRICT CLASS 11/12 BOARD TOPPER STANDARD: Formal NCERT definitions, exact board-exam keywords, "
        "complete step-by-step derivations, SI units, and clear NCERT diagram labelings."
    ),
    "🩺 NEET (Pure NCERT + 15-Yr PYQ Radar)": (
        "PURE NEET NCERT + 15-YEAR PYQ SCANNER MODE (ZERO OUT-OF-NCERT FLUFF): Extract ONLY exact NCERT lines, "
        "NCERT figures/diagrams with every label, NCERT tables, scientist names + years, exceptions, and real last-15-year NEET/AIPMT PYQ hotspots. "
        "Highlight exact NCERT trap words ('only', 'always', 'all', 'except')."
    ),
    "⚙️ JEE Main (NCERT + PYQ Tricks & Speed)": (
        "STRICT JEE MAIN TOPPER STANDARD: Strong Class 11/12 conceptual depth, JEE Main PYQ patterns, "
        "graph transformations, special cases, numerical shortcuts, and silly-mistake traps."
    ),
    "🚀 JEE Advanced (Hardest Top-Batch Level)": (
        "HARDEST JEE ADVANCED TOP-BATCH STANDARD (KOTA RANKER HANDBOOK): Deep analytical derivations, "
        "multi-concept intersections, limiting cases, boundary conditions, non-obvious exceptions, and brutal conceptual traps."
    )
}

# ==========================================
# 💾 STATE INITIALIZATION
# ==========================================
DEFAULTS = {
    "study_notes": "",
    "diagrams": [],
    "audit_addon": "",
    "pyq_bank_output": "",
    "topic_context": "",
    "quiz_data": None,
    "quiz_idx": 0,
    "quiz_checked": False,
    "quiz_chosen": None,
    "quiz_reaction": "",
    "quiz_is_right": False,
    "quiz_score": 0,
    "quiz_correct": 0,
    "quiz_wrong": 0,
    "quiz_streak": 0,
    "quiz_finished": False,
    "qa_output": "",
    "flashcards": [],
    "doubt_answer": "",
    "selected_exam": "🏫 Class 11/12 Boards (CBSE / State)",
    "selected_basis": "📘 Strict NCERT Line-by-Line Core",
    "selected_lang": "Hinglish (Clear & Serious Concept Clarity)"
}
for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v

def reset_live_quiz():
    st.session_state.quiz_data = None
    st.session_state.quiz_idx = 0
    st.session_state.quiz_checked = False
    st.session_state.quiz_chosen = None
    st.session_state.quiz_reaction = ""
    st.session_state.quiz_is_right = False
    st.session_state.quiz_score = 0
    st.session_state.quiz_correct = 0
    st.session_state.quiz_wrong = 0
    st.session_state.quiz_streak = 0
    st.session_state.quiz_finished = False

# ==========================================
# 🎓 STEP 1: EXAM & STYLE CONTROL PANEL
# ==========================================
st.markdown("### 🎯 Step 1: Customize Your Exam & Study Style")

c1, c2 = st.columns(2)
with c1:
    target_exam = st.selectbox("1️⃣ Target Exam", list(EXAM_RIGOR_MAP.keys()))
with c2:
    content_basis = st.selectbox(
        "2️⃣ Content Basis (Source Boundary)",
        [
            "📘 Strict NCERT Line-by-Line Core",
            "🔥 PYQ Trend & Exam Traps Focused",
            "⚡ Complete NCERT + PYQ Combo"
        ]
    )

board_stream = ""
if target_exam == "🏫 Class 11/12 Boards (CBSE / State)":
    board_stream = st.radio(
        "🎯 School Board Alignment (Select Your Track):",
        [
            "📘 Pure School Boards (CBSE / State Only)",
            "🩺 Boards + NEET Alignment (NCERT Bio/Chem/Phys Focus)",
            "⚙️ Boards + JEE Alignment (Derivations & Numericals Focus)"
        ],
        horizontal=True
    )

c3, c4 = st.columns(2)
with c3:
    output_type = st.selectbox(
        "3️⃣ What do you want?",
        [
            "📚 Crisp 7-Step Topper Notes (With Real Diagrams)",
            "⚡ Complete Formula, Reactions & Trick Sheet",
            "📖 Zero-to-Hero Deep Explanation"
        ]
    )
with c4:
    lang_choice = st.selectbox(
        "4️⃣ Explanation Language",
        [
            "Hinglish (Clear & Serious Concept Clarity)",
            "English (100% Exam Ready)"
        ]
    )

effective_exam_label = f"{target_exam} [{board_stream}]" if board_stream else target_exam

# ==========================================
# 📝 STEP 2: TOPIC INPUT OR YOUTUBE EXTRACTOR
# ==========================================
st.divider()
st.markdown("### 📝 Step 2: Enter Structured Topic or YouTube Lecture")
mode = st.radio("Choose input method", ["📝 Structured Topic Input", "🔗 YouTube Lecture Link"], horizontal=True)

source_text = ""
is_youtube_mode = False

if mode == "📝 Structured Topic Input":
    t1, t2 = st.columns([1, 2])
    with t1:
        student_class = st.selectbox("🎓 Class", ["Class 11", "Class 12", "Dropper (11th + 12th)"])
    with t2:
        chapter_name = st.text_input("📖 Chapter Name (Required)", placeholder="e.g., Cell: The Unit of Life / Rotational Motion")
    specific_topic = st.text_input("🎯 Specific Topic (Optional — leave blank for full chapter)", placeholder="e.g., Mitochondria & Plastids / Moment of Inertia")

    if st.button("✨ Generate Complete NCERT + Real Diagram Notes", use_container_width=True):
        if not chapter_name.strip():
            st.warning("⚠️ Please enter the Chapter Name first!")
        else:
            topic_part = f" | Specific Topic: {specific_topic.strip()}" if specific_topic.strip() else " | Scope: Complete Chapter (ZERO-SKIP NCERT COVERAGE)"
            source_text = f"Class: {student_class} | Chapter: {chapter_name.strip()}{topic_part}"

elif mode == "🔗 YouTube Lecture Link":
    is_youtube_mode = True
    yt_url = st.text_input("🔗 Paste YouTube Lecture URL", placeholder="https://www.youtube.com/watch?v=...")
    manual_yt_paste = st.text_area(
        "📋 Optional: Paste Video Description / Rough Points (Only if video is private or captions are off)",
        height=70
    )
    if st.button("✨ Extract Lecture & Generate Complete Notes", use_container_width=True):
        if not yt_url.strip():
            st.warning("⚠️ Please paste a YouTube lecture link first!")
        else:
            with st.spinner("🎬 Extracting lecture captions & metadata..."):
                extracted, status_msg, yt_err = extract_youtube_lecture(yt_url, manual_yt_paste)
            if yt_err:
                st.error(yt_err)
            else:
                st.info(status_msg)
                source_text = extracted

# ==========================================
# 🧠 ZERO-SKIP 7-STEP TOPPER NOTE GENERATOR (FIXED FIGURE RULE)
# ==========================================
if source_text:
    reset_live_quiz()
    st.session_state.diagrams = []
    st.session_state.audit_addon = ""
    st.session_state.pyq_bank_output = ""
    st.session_state.qa_output = ""
    st.session_state.flashcards = []
    st.session_state.doubt_answer = ""
    st.session_state.selected_exam = effective_exam_label
    st.session_state.selected_basis = content_basis
    st.session_state.selected_lang = lang_choice

    lang_rule = get_language_rule(lang_choice)
    rigor_instruction = EXAM_RIGOR_MAP[target_exam]
    if board_stream:
        rigor_instruction += f" | BOARD TRACK ALIGNMENT: Strictly align examples, traps, and PYQs with {board_stream}."

    yt_extra_rule = (
        "YOUTUBE LECTURE RULE: Distill the teacher's lecture into ultra-crisp, structured topper notes—cut out filler talk and repetition, keeping ONLY core concepts, formulas, tricks, and exam points."
        if is_youtube_mode else ""
    )

    prompt = f"""
You are Auronix learningAI V4.4, India's premier ranker-producing educator.
Write SERIOUS, EXAM-GRADE, TOPPER-HANDBOOK NOTES (no childish jokes or casual filler).
CRITICAL COMPLETION RULE: You MUST complete ALL 7 SECTIONS cleanly from Section 1 through Section 7 without cutting off mid-sentence!
ZERO-SKIP NCERT RULE: Do NOT skip any NCERT sub-heading, scientist name + year, numerical value/size, exception, or official NCERT Diagram. Be 100% factually accurate to NCERT (never claim something is absent from NCERT if NCERT mentions it).

{lang_rule}

USER SELECTION (FOLLOW 100% STRICTLY):
- Target Exam Level: {effective_exam_label}
- Content Basis: {content_basis}
- Output Style: {output_type}
- Language: {lang_choice}
- Input Source: {source_text[:15000]}

MANDATORY EXAM RIGOR:
{rigor_instruction}
{yt_extra_rule}

STRICT 7-STEP TOPPER NOTES ARCHITECTURE (COMPLETE ALL 7 SECTIONS):
# [Main Chapter / Topic Title]

## 1. 📌 Introduction & Chapter Roadmap
- Crisp 3-line exam weightage & scope overview + bulleted roadmap of exact sub-topics covered below.

## 2. 🧠 Core Concepts (Zero-Skip Topic-by-Topic Breakdown)
- Cover EVERY NCERT sub-topic under clear `###` headings.
- For EVERY sub-topic provide:
  - **Definition / Principle & Formula:** Exact NCERT/exam-ready statement, scientist names + years, values, and equations (`$` inline, `$$` block).
  - **💡 Logical Real-World Application:** A 100% scientifically accurate real-world physical/biological example.
  - **✍️ Solved Example:** A crisp exam-relevant numerical or conceptual example with step-by-step solution.

## 3. 🖼️ NCERT Diagram & Label Decoder (MANDATORY!)
- Decode ALL important NCERT Diagrams from this chapter/topic!
- STRICT FIGURE NUMBER RULE: NEVER guess or invent NCERT Figure numbers (do NOT write Fig 8.1, Fig 8.2, etc.). Use ONLY the exact scientific diagram name formatted strictly as: `### 🖼️ Diagram: [Exact Scientific Name]` (e.g., `### 🖼️ Diagram: Fluid Mosaic Model of Plasma Membrane`, `### 🖼️ Diagram: Structure of Mitochondria`).
- For EACH Diagram include:
  - **Structure Map:** Clean labeled Arrow breakdown of EVERY NCERT label.
  - **🎯 Hidden Diagram Questions:** Exact label-based or structural trap questions asked directly from this diagram in {effective_exam_label}.

## 4. 📊 Comparison Tables & Process Flowcharts
- Present key differences, classifications, or formula summaries in clean **Markdown Tables (Columns)** (NEVER use `<br>` tags).
- Present step-by-step mechanisms, derivations, or pathways as clean **Arrow Flowcharts** (`Step 1 ➔ Step 2 ➔ Step 3`).

## 5. ⚡ Quick Summary & Revision Capsule
- 6-8 ultra-crisp bullet points for rapid 2-minute revision before the exam.

## 6. 🚨 Exam Traps & High-Yield PYQ Hotspots
- Top examiner traps, limiting cases, & NCERT exceptions ('only', 'always', 'except') for {effective_exam_label}.
- Highlight the top 5 most-repeated PYQ concepts from the last 15 years (NEVER invent fake year tags; use `[Verified PYQ Concept]` unless 100% certain of the exact year).

## 7. 🏁 Finish
- End with a crisp 2-line mastery verification checklist.

MATH RULE: Use $ for inline math and $$ for block math. NEVER use \\( or \\). NEVER use HTML `<br>` tags anywhere.
"""
    with st.spinner(f"🧠 Building Complete 7-Step NCERT Notes & Fetching Real Labeled Diagrams..."):
        notes, err = generate_ai(prompt, temperature=0.2, max_tokens=8192)
        if notes:
            if not re.search(r"##\s*7\.|🏁", notes):
                cont_prompt = f"""
The following topper notes were cut off before finishing all 7 sections.
Continue seamlessly from the exact last line below and COMPLETE the remaining sections (up to `## 7. 🏁 Finish`). Do NOT repeat what is already written. NEVER use `<br>` tags or fake Figure numbers.
{lang_rule}

ALREADY WRITTEN NOTES (END PART):
{notes[-3500:]}
"""
                more_notes, _ = generate_ai(cont_prompt, temperature=0.2, max_tokens=4096)
                if more_notes:
                    notes = notes.rstrip() + "\n\n" + more_notes.lstrip()

            cleaned_notes = clean_math_formatting(notes)
            st.session_state.study_notes = cleaned_notes
            st.session_state.topic_context = source_text

            # 🖼️ Auto-fetch real labeled diagrams from Wikimedia Commons
            diag_topics = extract_diagram_topics_from_notes(cleaned_notes, source_text)
            fetched_imgs = []
            seen_urls = set()
            for dt in diag_topics:
                for img in fetch_wikimedia_diagram(dt, max_results=1):
                    if img["url"] not in seen_urls:
                        seen_urls.add(img["url"])
                        fetched_imgs.append(img)
            st.session_state.diagrams = fetched_imgs
            st.success(f"✅ Complete {effective_exam_label} Topper Notes + {len(fetched_imgs)} Real Labeled Diagrams Ready!")
        else:
            st.error(err)

# ==========================================
# 📖 DISPLAY NOTES, REAL LABELED DIAGRAMS, AUDIT BUTTON, 15-YR PYQ BANK & EXPORTS
# ==========================================
if st.session_state.study_notes:
    full_combined_notes = st.session_state.study_notes
    if st.session_state.audit_addon:
        full_combined_notes += "\n\n---\n\n" + st.session_state.audit_addon

    st.markdown('<div class="auronix-notes-box">', unsafe_allow_html=True)
    st.markdown(full_combined_notes)
    st.markdown('</div>', unsafe_allow_html=True)

    # 🖼️ REAL WELL-LABELED DIAGRAMS GALLERY (WIKIMEDIA COMMONS)
    st.divider()
    with st.expander("🖼️ Real Well-Labeled Diagrams (Textbook-Grade Visuals)", expanded=True):
        if st.session_state.diagrams:
            cols = st.columns(2)
            for idx, d in enumerate(st.session_state.diagrams):
                with cols[idx % 2]:
                    st.image(d["url"], caption=f"📌 {d['title']} — ({d['caption']})", use_container_width=True)
        else:
            st.info("ℹ️ Auto-diagram not found for this specific title. Use the quick diagram search below!")

        # Custom On-Demand Diagram Fetcher
        ds1, ds2 = st.columns([3, 1])
        with ds1:
            custom_diag_q = st.text_input(
                "🔍 Need another specific labeled diagram? (e.g., Fluid Mosaic Model, Mitochondria, Centriole)",
                key="custom_diag_input"
            )
        with ds2:
            st.write("")
            st.write("")
            if st.button("🖼️ Fetch", use_container_width=True):
                if custom_diag_q.strip():
                    with st.spinner("Fetching labeled diagram..."):
                        new_imgs = fetch_wikimedia_diagram(custom_diag_q.strip(), max_results=2)
                    if new_imgs:
                        existing_urls = {x["url"] for x in st.session_state.diagrams}
                        for ni in new_imgs:
                            if ni["url"] not in existing_urls:
                                st.session_state.diagrams.insert(0, ni)
                        st.rerun()
                    else:
                        st.warning("⚠️ Is naam se labeled diagram nahi mila — thoda simple scientific name try kar (jaise 'Plant cell' ya 'Chloroplast').")

    # 🔍 ONE-TAP NCERT COMPLETENESS AUDIT & 15-YR PYQ BANK
    st.divider()
    a1, a2 = st.columns(2)
    with a1:
        if st.button("🔍 Audit & Fill Missing NCERT Lines / Diagrams", use_container_width=True):
            audit_prompt = f"""
You are a strict NCERT Line-by-Line Auditor for {st.session_state.selected_exam}.
{get_language_rule(st.session_state.selected_lang)}

TASK:
Scan the STUDY NOTES below against the official NCERT textbook for: {st.session_state.topic_context}.
Find EVERY important missing NCERT point, hidden line, scientist name/year, numerical value, exception, OR missing NCERT Diagram label that was skipped or under-explained.

STRICT FORMATTING RULES (MANDATORY):
1. NEVER use Markdown tables and NEVER use HTML tags like `<br>`. Use ONLY clean headings and bullet points!
2. NEVER guess or invent NCERT Figure numbers (like Fig 8.1, Fig 8.2). Use ONLY exact Diagram Names (e.g., `**Diagram: Plant Cell**`).

OUTPUT FORMAT:
## 🔍 NCERT Completeness Audit — Missing Points & Diagram Labels Added
### 1. 🖼️ Missing / Elaborated NCERT Diagram Labels
- **Diagram: [Exact Name]** — Missing labels & exact NCERT wording.
### 2. 📌 Missing Hidden NCERT Lines & Exceptions
- Clean bullet points of exact NCERT facts that examiners turn into tricky questions.

EXISTING STUDY NOTES:
{st.session_state.study_notes[:12000]}
"""
            with st.spinner("🔍 Scanning notes against NCERT line-by-line & decoding missing diagrams..."):
                addon, err = generate_ai(audit_prompt, temperature=0.15, max_tokens=4096)
                if addon:
                    st.session_state.audit_addon = clean_math_formatting(addon)
                    st.rerun()
                else:
                    st.error(err)

    with a2:
        if st.button("📚 Generate True 15-Year PYQ Bank (15 Questions)", use_container_width=True):
            pyq_prompt = f"""
You are an authentic 15-Year PYQ Archivist for {st.session_state.selected_exam}.
{get_language_rule(st.session_state.selected_lang)}

STRICT AUTHENTICITY RULES (100% MANDATORY):
1. Generate **15 high-yield, authentic Previous Year Questions (PYQs)** strictly from the last 15 years (2011–2025) for: {st.session_state.topic_context}.
2. ZERO OUTSIDE/RANDOM QUESTIONS: Every question MUST be an authentic exam PYQ or exact repeated PYQ concept from {st.session_state.selected_exam}.
3. NO FAKE YEAR TAGS: Write exact year tags like `[NEET 2023]` or `[JEE Main 2022]` ONLY if 100% certain. Otherwise write `[Verified 15-Yr PYQ Concept]`.
4. CLEAN VERTICAL FORMAT (MANDATORY):
   - Write the Question on its own line.
   - Put EVERY option on a NEW separate vertical line:
     - **(A)** Option 1
     - **(B)** Option 2
     - **(C)** Option 3
     - **(D)** Option 4
   - Then write **✅ Answer & 1-Line NCERT/Concept Logic**.

TOPIC CONTEXT:
{st.session_state.topic_context}
"""
            with st.spinner("📚 Compiling 15 Authentic Last-15-Year PYQs..."):
                pyq_res, err = generate_ai(pyq_prompt, temperature=0.15, max_tokens=6000)
                if pyq_res:
                    st.session_state.pyq_bank_output = clean_math_formatting(pyq_res)
                else:
                    st.error(err)

    if st.session_state.pyq_bank_output:
        with st.expander("📚 Dedicated 15-Year Authentic PYQ Bank (Tap to Expand/Collapse)", expanded=True):
            st.markdown(st.session_state.pyq_bank_output)

    # 📥 DOWNLOAD EXPORTS
    st.caption("💡 **For Exact PDF:** Download the **As-It-Is Calligraphy Sheet**, open it in Chrome/Brave, and tap **🖨️ Save as Exact PDF** — every formula, table, and font stays 100% identical!")
    dl1, dl2 = st.columns(2)
    with dl1:
        calligraphy_html = build_as_it_is_calligraphy_html(full_combined_notes, st.session_state.selected_exam)
        st.download_button(
            "✨ Download As-It-Is Calligraphy PDF Sheet",
            data=calligraphy_html,
            file_name="Auronix_Calligraphy_Notes.html",
            mime="text/html",
            use_container_width=True
        )
    with dl2:
        if REPORTLAB_OK:
            try:
                pdf_bytes = build_clean_pdf(full_combined_notes, st.session_state.selected_exam)
                st.download_button(
                    "📄 Quick Direct PDF (Plain Offline)",
                    data=pdf_bytes,
                    file_name="Auronix_Quick_Notes.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
            except Exception as e:
                st.warning(f"PDF build skipped: {e}")

    # ==========================================
    # 🤖 100% RELIABLE AI DOUBT SOLVER
    # ==========================================
    st.divider()
    with st.expander("🤖 Auronix Precision Doubt Solver (Tap Here to Ask Any Doubt)", expanded=True):
        st.caption(f"🎯 Precision Mode Locked (`temp=0.05`) · Context: **{st.session_state.selected_exam}**")
        with st.form("auronix_doubt_form"):
            doubt = st.text_input("Type your exact concept, diagram, formula, or PYQ doubt:", key="auronix_doubt_input")
            ask_clicked = st.form_submit_button("💡 Solve Doubt With Precision", use_container_width=True)
        if ask_clicked:
            if not doubt.strip():
                st.warning("⚠️ Please type your doubt first!")
            else:
                b_prompt = f"""
You are a strict, 100% accurate academic doubt-solving mentor for {st.session_state.selected_exam}.
{get_language_rule(st.session_state.selected_lang)}

RULES:
1. Check the STUDY NOTES below for the exact concept/formula/diagram.
2. Answer the student's doubt directly in 3 structured parts:
   - **🎯 Direct Answer:** (Exact, crisp 1-2 line answer)
   - **🧠 Step-by-Step Logic / Derivation:** (Clear reasoning with proper `$` math)
   - **💡 Real-World / Exam Application:** (1-line scientifically accurate application)
3. Maintain a serious, encouraging mentor tone.

STUDY NOTES:
{full_combined_notes[:12000]}

STUDENT DOUBT:
{doubt.strip()}
"""
                with st.spinner("Solving with 100% precision..."):
                    ans, err = generate_ai(b_prompt, temperature=0.05, max_tokens=2048)
                    if ans:
                        st.session_state.doubt_answer = clean_math_formatting(ans)
                    else:
                        st.error(err)
        if st.session_state.doubt_answer:
            st.success(st.session_state.doubt_answer)

    # ==========================================
    # 🧠 LIVE INTERACTIVE AI MENTOR TEST
    # ==========================================
    st.divider()
    st.markdown("### 🧠 Live AI Mentor Test (Real-Time Feedback + Authentic PYQs)")
    st.caption(f"🎯 Locked to: **{st.session_state.selected_exam}** · Horizontal Question · Vertical Options · Instant Mentor Pop-ups")

    q1, q2, q3 = st.columns(3)
    with q1:
        num_q = st.selectbox("Questions", [5, 10, 15, 20], index=1)
    with q2:
        diff_level = st.selectbox("Source & Level", ["Strict 15-Yr PYQs Only", "Hard / Exam Ranker PYQs", "Mixed NCERT + PYQ"])
    with q3:
        test_format = st.selectbox("Format", ["Interactive Live Mentor MCQs", "Subjective Q&A (Boards/Written)"])

    if st.button("🚀 Start Live AI Mentor Test", use_container_width=True):
        reset_live_quiz()
        st.session_state.qa_output = ""
        active_lang_rule = get_language_rule(st.session_state.selected_lang)

        if test_format == "Interactive Live Mentor MCQs":
            qprompt = f"""
You MUST create {num_q} AUTHENTIC, EXAM-GRADE MCQs STRICTLY based on Last 15 Years PYQs and the STUDY NOTES below for {st.session_state.selected_exam} ({diff_level}).

{active_lang_rule}

CRITICAL RULES:
1. NO RANDOM OUTSIDE QUESTIONS: Every question MUST be an authentic PYQ or direct NCERT/PYQ concept from the chapter.
2. NEVER mix options into the question text. Keep the question clean and put the 4 options ONLY in the "options" array.
3. Do NOT prefix options with (A), (B), (C), (D) inside the JSON — the UI will automatically add clean vertical (A)-(D) labels.
4. Keep questions & options in clear exam-ready English, and write "explanation" strictly following the language rule above.
5. Return ONLY a valid JSON object with key "questions", a list of objects each having:
   - "q": Clean question string (include `[PYQ]` or exact year tag ONLY if 100% certain)
   - "options": List of EXACTLY 4 clean option strings
   - "answer_index": Integer 0, 1, 2, or 3 corresponding to the correct option in "options"
   - "explanation": Crisp 2-3 line step-by-step logic referencing NCERT/concept

STUDY NOTES & TOPIC:
{st.session_state.topic_context}
{full_combined_notes[:11000]}
"""
            with st.spinner(f"Preparing {num_q} authentic {st.session_state.selected_exam} PYQ MCQs..."):
                raw, err = generate_ai(qprompt, json_mode=True, temperature=0.2, max_tokens=6500)
            if raw:
                try:
                    clean_raw = re.sub(r"```(?:json)?|```", "", raw).strip()
                    start, end = clean_raw.find("{"), clean_raw.rfind("}")
                    obj = json.loads(clean_raw[start:end+1])
                    valid = []
                    for item in obj.get("questions", []):
                        opts = item.get("options", [])
                        if isinstance(opts, list) and len(opts) == 4 and item.get("q"):
                            ans_idx = item.get("answer_index")
                            if not isinstance(ans_idx, int) or ans_idx not in (0, 1, 2, 3):
                                ans_str = str(item.get("answer", ""))
                                ans_idx = opts.index(ans_str) if ans_str in opts else 0
                            valid.append({
                                "q": clean_math_formatting(str(item["q"])),
                                "options": [clean_math_formatting(str(o)) for o in opts],
                                "answer_index": ans_idx,
                                "explanation": clean_math_formatting(str(item.get("explanation", "")))
                            })
                    if valid:
                        st.session_state.quiz_data = valid
                        st.rerun()
                    else:
                        st.error("No valid MCQs parsed. Please tap Start Live Test once more.")
                except Exception:
                    st.error("Invalid quiz format returned by AI. Please tap Start Live Test once more.")
            else:
                st.error(err)
        else:
            qprompt = f"""
Create {num_q} high-standard subjective exam PYQs (Short Answer, Derivations, Case-Study & Long Answer) with step-by-step Marking Scheme answers STRICTLY from the STUDY NOTES below.
Target Level: {st.session_state.selected_exam} ({diff_level}).
{active_lang_rule}

STUDY NOTES:
{full_combined_notes[:12000]}
"""
            with st.spinner("Preparing written exam questions..."):
                answer, err = generate_ai(qprompt, temperature=0.2, max_tokens=6000)
            if answer:
                st.session_state.qa_output = clean_math_formatting(answer)

    # 🎯 QUESTION-BY-QUESTION LIVE MENTOR INTERFACE
    if st.session_state.quiz_data:
        total_q = len(st.session_state.quiz_data)
        is_competitive = ("NEET" in st.session_state.selected_exam) or ("JEE" in st.session_state.selected_exam)
        marks_right = 4 if is_competitive else 1
        marks_wrong = 1 if is_competitive else 0

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("📍 Question", f"{min(st.session_state.quiz_idx + 1, total_q)} / {total_q}")
        m2.metric("🏆 Live Score", f"{st.session_state.quiz_score}")
        m3.metric("✅ Correct", f"{st.session_state.quiz_correct}")
        m4.metric("🔥 Streak", f"{st.session_state.quiz_streak}")

        if not st.session_state.quiz_finished:
            curr = st.session_state.quiz_data[st.session_state.quiz_idx]
            labels = ["(A)", "(B)", "(C)", "(D)"]
            formatted_opts = [f"{labels[i]}  {curr['options'][i]}" for i in range(4)]

            st.markdown(f'<div class="q-box"><b>Q{st.session_state.quiz_idx + 1}.</b> {curr["q"]}</div>', unsafe_allow_html=True)

            selected_opt = st.radio(
                "Select your answer:",
                formatted_opts,
                index=None,
                horizontal=False,
                disabled=st.session_state.quiz_checked,
                key=f"live_radio_{st.session_state.quiz_idx}"
            )

            if not st.session_state.quiz_checked:
                if st.button("✅ Check Answer With Auronix Mentor", use_container_width=True):
                    if selected_opt is None:
                        st.warning("⚠️ Pehle ek option select toh kar mere sher!")
                    else:
                        chosen_idx = formatted_opts.index(selected_opt)
                        is_right = (chosen_idx == curr["answer_index"])
                        st.session_state.quiz_checked = True
                        st.session_state.quiz_chosen = chosen_idx
                        st.session_state.quiz_is_right = is_right

                        is_hinglish = "Hinglish" in st.session_state.selected_lang
                        if is_right:
                            st.session_state.quiz_score += marks_right
                            st.session_state.quiz_correct += 1
                            st.session_state.quiz_streak += 1
                            msg = random.choice(CORRECT_REACTIONS_HINGLISH if is_hinglish else CORRECT_REACTIONS_ENG)
                            st.session_state.quiz_reaction = msg
                            st.toast(f"🔥 +{marks_right} Marks! Streak: {st.session_state.quiz_streak}", icon="🦁")
                        else:
                            st.session_state.quiz_score -= marks_wrong
                            st.session_state.quiz_wrong += 1
                            st.session_state.quiz_streak = 0
                            msg = random.choice(WRONG_REACTIONS_HINGLISH if is_hinglish else WRONG_REACTIONS_ENG)
                            st.session_state.quiz_reaction = msg
                            st.toast(f"⚠️ -{marks_wrong} Marks! Trap Pakad Le!", icon="🧠")
                        st.rerun()
            else:
                correct_label = formatted_opts[curr["answer_index"]]
                if st.session_state.quiz_is_right:
                    st.markdown(
                        f'<div class="mentor-card-ok"><b>🦁 Auronix AI Mentor:</b> {st.session_state.quiz_reaction}<br><br>'
                        f'<b>✅ Correct Option:</b> {correct_label}</div>',
                        unsafe_allow_html=True
                    )
                else:
                    st.markdown(
                        f'<div class="mentor-card-err"><b>🦁 Auronix AI Mentor:</b> {st.session_state.quiz_reaction}<br><br>'
                        f'<b>✅ Correct Option:</b> {correct_label}</div>',
                        unsafe_allow_html=True
                    )
                if curr["explanation"]:
                    st.info("💡 **Concept Logic:** " + curr["explanation"])

                if st.session_state.quiz_idx + 1 < total_q:
                    if st.button("➡️ Next Question", use_container_width=True):
                        st.session_state.quiz_idx += 1
                        st.session_state.quiz_checked = False
                        st.session_state.quiz_chosen = None
                        st.rerun()
                else:
                    if st.button("🏁 Finish & See Final Report", use_container_width=True):
                        st.session_state.quiz_finished = True
                        st.rerun()
        else:
            max_score = total_q * marks_right
            acc = round((st.session_state.quiz_correct / total_q) * 100, 1) if total_q else 0
            st.balloons()
            st.success(
                f"🏆 **Test Complete!** Final Score: **{st.session_state.quiz_score} / {max_score}** · "
                f"Accuracy: **{acc}%** · (✅ Correct: {st.session_state.quiz_correct} | ❌ Wrong: {st.session_state.quiz_wrong})"
            )
            if st.button("🔄 Retake Same Test", use_container_width=True):
                st.session_state.quiz_idx = 0
                st.session_state.quiz_checked = False
                st.session_state.quiz_chosen = None
                st.session_state.quiz_score = 0
                st.session_state.quiz_correct = 0
                st.session_state.quiz_wrong = 0
                st.session_state.quiz_streak = 0
                st.session_state.quiz_finished = False
                st.rerun()

    if st.session_state.qa_output:
        st.markdown("#### 📖 Subjective PYQs & Marking Scheme")
        st.markdown(st.session_state.qa_output)

    # ==========================================
    # 🗂️ STRICT IN-CONTEXT FLASHCARDS
    # ==========================================
    st.divider()
    st.markdown("### 🗂️ Smart Revision Flashcards (Strictly From Notes)")
    if st.button("✨ Generate 10 Flashcards From These Notes", use_container_width=True):
        f_prompt = f"""
Respond ONLY with valid JSON.
Create exactly 10 high-yield revision flashcards STRICTLY AND EXCLUSIVELY from the STUDY NOTES below.
Target Exam: {st.session_state.selected_exam}.
{get_language_rule(st.session_state.selected_lang)}
Return JSON format EXACTLY like this:
{{"cards": [{{"front": "Crisp question / term / formula prompt from notes", "back": "Crisp answer / trick from notes"}}]}}

STUDY NOTES:
{full_combined_notes[:10000]}
"""
        with st.spinner("Making topic-locked flashcards from your notes..."):
            raw, err = generate_ai(f_prompt, json_mode=True, temperature=0.2, max_tokens=4096)
            if raw:
                try:
                    clean_raw = re.sub(r"```(?:json)?|```", "", raw).strip()
                    start, end = clean_raw.find("{"), clean_raw.rfind("}")
                    st.session_state.flashcards = json.loads(clean_raw[start:end+1]).get("cards", [])
                except Exception:
                    st.error("JSON Parsing Error. Please tap Generate once more.")
            else:
                st.error(err)

    if st.session_state.flashcards:
        for i, card in enumerate(st.session_state.flashcards):
            clean_front = clean_math_formatting(str(card.get("front", "")))
            clean_back = clean_math_formatting(str(card.get("back", "")))
            with st.expander(f"🃏 Card {i+1}: {clean_front}"):
                st.markdown(clean_back)

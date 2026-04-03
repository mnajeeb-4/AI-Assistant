import streamlit as st
import anthropic
import time

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Chat",
    page_icon="✦",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&display=swap');

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
    background: linear-gradient(135deg, #0a0a1a 0%, #0d1b2a 40%, #1a0a2e 70%, #0a1628 100%) !important;
    min-height: 100vh;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}
[data-testid="stAppViewContainer"]::before {
    content:''; position:fixed; top:-20%; left:-20%; width:60%; height:60%;
    background:radial-gradient(circle, rgba(120,80,255,0.15) 0%, transparent 70%);
    border-radius:50%; animation:float1 8s ease-in-out infinite; pointer-events:none; z-index:0;
}
[data-testid="stAppViewContainer"]::after {
    content:''; position:fixed; bottom:-10%; right:-10%; width:50%; height:50%;
    background:radial-gradient(circle, rgba(0,180,255,0.12) 0%, transparent 70%);
    border-radius:50%; animation:float2 10s ease-in-out infinite; pointer-events:none; z-index:0;
}
@keyframes float1 { 0%,100%{transform:translate(0,0) scale(1)} 50%{transform:translate(30px,20px) scale(1.1)} }
@keyframes float2 { 0%,100%{transform:translate(0,0) scale(1)} 50%{transform:translate(-20px,-30px) scale(1.05)} }

#MainMenu,footer,header,[data-testid="stToolbar"],[data-testid="stDecoration"],[data-testid="stStatusWidget"]{display:none!important}
[data-testid="stVerticalBlock"]{gap:0!important}

/* Sidebar */
[data-testid="stSidebar"]{background:rgba(10,10,26,0.97)!important;backdrop-filter:blur(40px)!important;border-right:1px solid rgba(255,255,255,0.06)!important}
[data-testid="stSidebar"] p,[data-testid="stSidebar"] label,[data-testid="stSidebar"] h1,[data-testid="stSidebar"] h2,[data-testid="stSidebar"] h3{color:rgba(255,255,255,0.75)!important}
[data-testid="stSidebar"] input{background:rgba(255,255,255,0.06)!important;border:1px solid rgba(255,255,255,0.12)!important;border-radius:12px!important;color:white!important;font-size:13px!important}
[data-testid="stSidebar"] input:focus{border-color:rgba(120,80,255,0.5)!important;box-shadow:0 0 0 2px rgba(120,80,255,0.15)!important}

/* API screen */
.api-screen{display:flex;flex-direction:column;align-items:center;justify-content:center;padding:50px 20px;text-align:center}
.api-icon{font-size:62px;margin-bottom:20px;filter:drop-shadow(0 0 24px rgba(120,80,255,0.6));animation:breathe 3s ease-in-out infinite}
@keyframes breathe{0%,100%{transform:scale(1);filter:drop-shadow(0 0 20px rgba(120,80,255,0.5))}50%{transform:scale(1.07);filter:drop-shadow(0 0 32px rgba(120,80,255,0.85))}}
.api-title{font-size:25px;font-weight:600;color:white;margin-bottom:10px;letter-spacing:-0.5px}
.api-sub{font-size:14px;color:rgba(255,255,255,0.38);margin-bottom:30px;line-height:1.6;max-width:300px}
.api-box{background:rgba(255,255,255,0.04);backdrop-filter:blur(30px);border:1px solid rgba(255,255,255,0.08);border-radius:24px;padding:30px;width:100%;max-width:400px;box-shadow:0 8px 32px rgba(0,0,0,0.4),inset 0 1px 0 rgba(255,255,255,0.08)}
.api-hint{font-size:12px;color:rgba(255,255,255,0.28);margin-top:14px;line-height:1.5}
.api-hint a{color:rgba(140,100,255,0.9);text-decoration:none}

/* Header */
.chat-header{background:rgba(255,255,255,0.04);backdrop-filter:blur(40px) saturate(180%);-webkit-backdrop-filter:blur(40px) saturate(180%);border:1px solid rgba(255,255,255,0.08);border-radius:24px;padding:18px 24px;margin:16px 0 12px 0;display:flex;align-items:center;gap:14px;box-shadow:0 8px 32px rgba(0,0,0,0.4),inset 0 1px 0 rgba(255,255,255,0.1)}
.chat-avatar{width:46px;height:46px;background:linear-gradient(135deg,#7c3aed,#2563eb,#0ea5e9);border-radius:15px;display:flex;align-items:center;justify-content:center;font-size:20px;box-shadow:0 4px 16px rgba(120,80,255,0.4);flex-shrink:0}
.chat-title{flex:1}
.chat-title h1{font-size:19px;font-weight:600;background:linear-gradient(90deg,#fff 0%,rgba(255,255,255,0.75) 100%);-webkit-background-clip:text;-webkit-text-fill-color:transparent;letter-spacing:-0.3px;line-height:1;margin-bottom:3px}
.chat-title p{font-size:12px;color:rgba(255,255,255,0.32)}
.status-dot{width:8px;height:8px;border-radius:50%;background:#34d399;box-shadow:0 0 10px #34d399;animation:pulse 2s ease-in-out infinite}
@keyframes pulse{0%,100%{opacity:1;box-shadow:0 0 10px #34d399}50%{opacity:0.5;box-shadow:0 0 4px #34d399}}

/* Messages */
.messages-wrap{padding:8px 4px;display:flex;flex-direction:column;gap:12px}
.msg-row{display:flex;align-items:flex-end;gap:10px;animation:slideIn 0.3s cubic-bezier(0.34,1.56,0.64,1)}
@keyframes slideIn{from{opacity:0;transform:translateY(12px) scale(0.97)}to{opacity:1;transform:translateY(0) scale(1)}}
.msg-row.user{flex-direction:row-reverse}
.msg-icon{width:32px;height:32px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:14px;flex-shrink:0}
.msg-icon.ai-icon{background:linear-gradient(135deg,#7c3aed,#2563eb);box-shadow:0 2px 8px rgba(120,80,255,0.35)}
.msg-icon.user-icon{background:linear-gradient(135deg,#374151,#1f2937);border:1px solid rgba(255,255,255,0.1)}
.bubble{max-width:72%;padding:13px 17px;border-radius:20px;font-size:15px;line-height:1.6;word-wrap:break-word}
.bubble.user-bubble{background:linear-gradient(135deg,#4f46e5,#7c3aed);color:#fff;border-bottom-right-radius:6px;box-shadow:0 4px 20px rgba(99,88,245,0.35)}
.bubble.ai-bubble{background:rgba(255,255,255,0.06);backdrop-filter:blur(20px);border:1px solid rgba(255,255,255,0.1);color:rgba(255,255,255,0.9);border-bottom-left-radius:6px;box-shadow:0 4px 24px rgba(0,0,0,0.3),inset 0 1px 0 rgba(255,255,255,0.08)}
.msg-time{font-size:10px;color:rgba(255,255,255,0.22);margin-top:4px;padding:0 4px}
.msg-row.user .msg-time{text-align:right}
.msg-row.assistant .msg-time{text-align:left}

/* Empty state */
.empty-state{text-align:center;padding:50px 20px 30px;color:rgba(255,255,255,0.35)}
.empty-state .big-icon{font-size:54px;margin-bottom:16px;filter:drop-shadow(0 0 20px rgba(120,80,255,0.5));animation:breathe 3s ease-in-out infinite}
.empty-state h2{font-size:21px;font-weight:600;color:rgba(255,255,255,0.7);margin-bottom:8px}
.empty-state p{font-size:14px;line-height:1.6;max-width:280px;margin:0 auto 24px}
.suggestions{display:flex;flex-wrap:wrap;gap:8px;justify-content:center}
.suggestion-pill{background:rgba(255,255,255,0.06);border:1px solid rgba(255,255,255,0.12);border-radius:100px;padding:8px 16px;font-size:13px;color:rgba(255,255,255,0.55);backdrop-filter:blur(10px)}

/* Typing */
.typing-indicator{display:flex;align-items:center;gap:10px;padding:8px 4px}
.typing-dots{display:flex;gap:4px;padding:14px 18px;background:rgba(255,255,255,0.06);backdrop-filter:blur(20px);border:1px solid rgba(255,255,255,0.1);border-radius:20px;border-bottom-left-radius:6px}
.typing-dots span{width:6px;height:6px;border-radius:50%;background:rgba(255,255,255,0.4);animation:dot-bounce 1.2s ease-in-out infinite}
.typing-dots span:nth-child(2){animation-delay:0.2s}
.typing-dots span:nth-child(3){animation-delay:0.4s}
@keyframes dot-bounce{0%,60%,100%{transform:translateY(0);opacity:0.4}30%{transform:translateY(-6px);opacity:1}}

/* Input */
.input-wrap{background:rgba(255,255,255,0.04);backdrop-filter:blur(40px) saturate(180%);border:1px solid rgba(255,255,255,0.08);border-radius:24px;padding:14px 14px 14px 18px;margin:12px 0 16px 0;box-shadow:0 8px 32px rgba(0,0,0,0.4),inset 0 1px 0 rgba(255,255,255,0.08)}
[data-testid="stTextArea"]>div>div>textarea{background:transparent!important;border:none!important;outline:none!important;box-shadow:none!important;color:rgba(255,255,255,0.9)!important;font-size:15px!important;font-family:'Inter',sans-serif!important;padding:0!important;resize:none!important;caret-color:#7c3aed!important}
[data-testid="stTextArea"]>div{border:none!important;background:transparent!important;padding:0!important}
[data-testid="stTextArea"]>label{display:none!important}
[data-testid="stTextArea"] textarea::placeholder{color:rgba(255,255,255,0.22)!important}

/* Buttons */
[data-testid="stButton"] button{background:linear-gradient(135deg,#7c3aed,#4f46e5)!important;color:white!important;border:none!important;border-radius:14px!important;padding:10px 20px!important;font-size:14px!important;font-weight:500!important;transition:all 0.2s cubic-bezier(0.34,1.56,0.64,1)!important;box-shadow:0 4px 16px rgba(120,80,255,0.35)!important}
[data-testid="stButton"] button:hover{transform:scale(1.04) translateY(-1px)!important}
[data-testid="stButton"] button:active{transform:scale(0.97)!important}
.clear-btn [data-testid="stButton"] button{background:rgba(255,255,255,0.07)!important;border:1px solid rgba(255,255,255,0.1)!important;box-shadow:none!important;color:rgba(255,255,255,0.45)!important;padding:7px 12px!important;font-size:12px!important;border-radius:10px!important}
.clear-btn [data-testid="stButton"] button:hover{background:rgba(255,60,60,0.15)!important;border-color:rgba(255,80,80,0.3)!important;color:rgba(255,120,120,0.9)!important;box-shadow:none!important}

[data-testid="stHorizontalBlock"]{align-items:flex-end!important;gap:10px!important}
[data-testid="column"]{padding:0!important}
::-webkit-scrollbar{width:4px}
::-webkit-scrollbar-track{background:transparent}
::-webkit-scrollbar-thumb{background:rgba(255,255,255,0.1);border-radius:4px}
</style>
""", unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "thinking" not in st.session_state:
    st.session_state.thinking = False
if "api_key" not in st.session_state:
    st.session_state.api_key = ""

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Settings")
    st.markdown("---")
    st.markdown("**🔑 API Key Badlo**")
    new_key = st.text_input("API Key", value=st.session_state.api_key, type="password",
                            placeholder="sk-ant-...", label_visibility="collapsed")
    if st.button("✅ Save Karo", use_container_width=True):
        st.session_state.api_key = new_key.strip()
        st.success("Saved!")
    if st.session_state.api_key:
        masked = st.session_state.api_key[:8] + "••••••"
        st.caption(f"Active: {masked}")
    st.markdown("---")
    st.markdown("""<small style='color:rgba(255,255,255,0.3);line-height:1.6'>
    Free key: <a href='https://console.anthropic.com' target='_blank'
    style='color:rgba(140,100,255,0.8)'>console.anthropic.com</a>
    </small>""", unsafe_allow_html=True)
    if st.session_state.messages:
        st.markdown("---")
        st.markdown('<div class="clear-btn">', unsafe_allow_html=True)
        if st.button("🗑 Chat Saaf Karo"):
            st.session_state.messages = []
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

# ── API key entry screen ──────────────────────────────────────────────────────
if not st.session_state.api_key:
    st.markdown("""
    <div class="api-screen">
      <div class="api-icon">✦</div>
      <div class="api-title">AI Chat Assistant</div>
      <div class="api-sub">Shuru karne ke liye apni free Anthropic API key daalo</div>
      <div class="api-box">
    """, unsafe_allow_html=True)

    key_in = st.text_input("key", type="password", placeholder="sk-ant-api03-...",
                           label_visibility="collapsed")
    if st.button("🚀 Chat Shuru Karo", use_container_width=True):
        if key_in.strip().startswith("sk-ant"):
            st.session_state.api_key = key_in.strip()
            st.rerun()
        else:
            st.error("Sahi key daalo — sk-ant- se shuru hoti hai")

    st.markdown("""
      <div class="api-hint">
        Free API key yahan se lo →
        <a href="https://console.anthropic.com" target="_blank">console.anthropic.com</a><br>
        Tumhari key sirf tumhare session mein rahegi 🔒
      </div></div></div>
    """, unsafe_allow_html=True)
    st.stop()

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="chat-header">
  <div class="chat-avatar">✦</div>
  <div class="chat-title">
    <h1>AI Assistant</h1>
    <p>Powered by Claude · Hamesha tayyar</p>
  </div>
  <div class="status-dot"></div>
</div>
""", unsafe_allow_html=True)

# ── Render messages ───────────────────────────────────────────────────────────
def render_messages():
    if not st.session_state.messages:
        st.markdown("""
        <div class="empty-state">
          <div class="big-icon">✦</div>
          <h2>Kya puchna chahte ho?</h2>
          <p>Main har sawaal ka jawab dene ke liye tayyar hoon — coding, likhna, ideas, kuch bhi!</p>
          <div class="suggestions">
            <span class="suggestion-pill">💡 Koi idea chahiye</span>
            <span class="suggestion-pill">🧑‍💻 Code likhna hai</span>
            <span class="suggestion-pill">✍️ Kuch likhna hai</span>
            <span class="suggestion-pill">🔍 Samajhna hai kuch</span>
          </div>
        </div>
        """, unsafe_allow_html=True)
        return
    html = '<div class="messages-wrap">'
    for msg in st.session_state.messages:
        role = msg["role"]
        content = msg["content"].replace("<","&lt;").replace(">","&gt;").replace("\n","<br>")
        ts = msg.get("time","")
        if role == "user":
            html += f'<div class="msg-row user"><div><div class="bubble user-bubble">{content}</div><div class="msg-time">{ts}</div></div><div class="msg-icon user-icon">👤</div></div>'
        else:
            html += f'<div class="msg-row assistant"><div class="msg-icon ai-icon">✦</div><div><div class="bubble ai-bubble">{content}</div><div class="msg-time">{ts}</div></div></div>'
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)

render_messages()

if st.session_state.thinking:
    st.markdown("""
    <div class="typing-indicator">
      <div class="msg-icon ai-icon">✦</div>
      <div class="typing-dots"><span></span><span></span><span></span></div>
    </div>""", unsafe_allow_html=True)

# ── Input ─────────────────────────────────────────────────────────────────────
st.markdown('<div class="input-wrap">', unsafe_allow_html=True)
col_input, col_btn = st.columns([5, 1])
with col_input:
    user_input = st.text_area("msg", placeholder="Apna sawaal likho...",
                              key="user_input", height=56, label_visibility="collapsed")
with col_btn:
    send = st.button("Send ➤", use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)

# ── AI call ───────────────────────────────────────────────────────────────────
def get_ai_response(history):
    try:
        client = anthropic.Anthropic(api_key=st.session_state.api_key)
        msgs = [{"role": m["role"], "content": m["content"]} for m in history]
        resp = client.messages.create(
            model="claude-opus-4-5",
            max_tokens=2048,
            system=(
                "Tum ek helpful, smart aur friendly AI assistant ho. "
                "Har sawaal ka seedha, clear aur helpful jawab do. "
                "Agar user Urdu/Hindi mein baat kare toh Urdu/Hindi mein jawab do, "
                "agar English mein baat kare toh English mein jawab do. "
                "Hamesha polite aur positive raho."
            ),
            messages=msgs,
        )
        return resp.content[0].text
    except Exception as e:
        err = str(e)
        if "401" in err or "auth" in err.lower():
            return "⚠️ API key galat hai. Sidebar mein dobara daalo."
        return f"⚠️ Masla: {err}"

if send and user_input and user_input.strip():
    now = time.strftime("%I:%M %p")
    st.session_state.messages.append({"role":"user","content":user_input.strip(),"time":now})
    st.session_state.thinking = True
    st.rerun()

if st.session_state.thinking:
    ai_reply = get_ai_response(st.session_state.messages)
    now = time.strftime("%I:%M %p")
    st.session_state.messages.append({"role":"assistant","content":ai_reply,"time":now})
    st.session_state.thinking = False
    st.rerun()

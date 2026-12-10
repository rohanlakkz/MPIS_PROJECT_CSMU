import json
import re

import streamlit as st
import streamlit.components.v1 as components


WELCOME_MESSAGE = (
    "Namaste India! I can help with case registration, public sightings, photo and video "
    "uploads, matching, privacy, and common troubleshooting."
)


RESPONSES = {
    "submit": (
        "For a public sighting, open the mobile submission app, choose Image or "
        "Video, upload clear media, and complete your name, 10-digit mobile number, "
        "and sighting location."
    ),
    "register": (
        "Officers can use Register New Case. Upload a clear front-facing photo, "
        "select the correct face if more than one is detected, complete the required "
        "case and complainant details, then select Save Case."
    ),
    "media": (
        "Use a well-lit, front-facing photo with one clearly visible face. For video, "
        "use a short clip with a visible face and avoid dark or blurry footage."
    ),
    "match": (
        "An administrator can open Match Cases and select Refresh. The system compares "
        "submitted sightings with registered cases and marks confirmed matches as Found."
    ),
    "status": (
        "Officers can review case status in All Cases. Public sightings are reviewed "
        "by the matching workflow, so a submission may remain Not Found until a match "
        "is confirmed."
    ),
    "privacy": (
        "Submit only information needed to identify the person. Case data and uploaded "
        "media are used by this system for review and matching. Contact your system "
        "administrator about data access or deletion."
    ),
    "trouble": (
        "If an upload fails, check the file type, use a smaller clear file, and retry. "
        "For a face detection failure, improve lighting and use a front-facing view."
    ),
    "contact": (
        "For account access, incorrect case data, or urgent operational support, "
        "contact your system administrator or the responsible investigating officer."
    ),
}


CHATBOT_STYLES = """
<style>
div[data-testid="stChatMessage"] {
    background: #ffffff !important;
    border: 1px solid #d6e1e8;
    border-radius: 10px;
    color: #17324d !important;
    margin-bottom: 0.55rem;
    padding: 0.75rem 1rem;
}
div[data-testid="stChatMessage"][aria-label="user"] {
    background: #e4f5f7 !important;
    border-color: #9ccfd5;
}
div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] p {
    color: #17324d !important;
}
div[data-testid="stButton"] button {
    background: #d9f1f4 !important;
    border: 1px solid #8fcbd2 !important;
    color: #17324d !important;
    font-weight: 650 !important;
}
div[data-testid="stButton"] button:hover {
    background: #b8e3e8 !important;
    border-color: #0b7285 !important;
    color: #17324d !important;
}
</style>
"""


def _intent_response(question: str) -> str:
    normalized = re.sub(r"[^a-z0-9 ]", " ", question.lower())
    words = set(normalized.split())

    if words & {"hello", "hi", "hey", "help"} and len(words) <= 4:
        return WELCOME_MESSAGE
    if words & {"privacy", "private", "secure", "security", "data"}:
        return RESPONSES["privacy"]
    if words & {"match", "matching", "facial", "recognition"}:
        return RESPONSES["match"]
    if words & {"status", "found", "progress", "review"}:
        return RESPONSES["status"]
    if words & {"photo", "image", "video", "face", "blurry", "lighting"}:
        return RESPONSES["media"]
    if words & {"register", "officer", "case", "missing"}:
        return RESPONSES["register"]
    if words & {"submit", "sighting", "public", "mobile", "report"}:
        return RESPONSES["submit"]
    if words & {"error", "failed", "failure", "problem", "issue", "upload"}:
        return RESPONSES["trouble"]
    if words & {"contact", "admin", "administrator", "support"}:
        return RESPONSES["contact"]

    return (
        "I can help with public sightings, officer case registration, uploads, "
        "matching, case status, privacy, and troubleshooting. Try asking about one "
        "of those topics."
    )


def _voice_question(key_prefix: str):
    """Capture and transcribe one spoken question when optional voice packages exist."""
    try:
        import speech_recognition as sr
        from streamlit_mic_recorder import mic_recorder
    except ImportError:
        st.caption(
            "Voice input is unavailable. Install `streamlit-mic-recorder` and "
            "`SpeechRecognition` to enable the microphone."
        )
        return None

    recording = mic_recorder(
        start_prompt="🎙️ Ask by voice",
        stop_prompt="⏹️ Stop recording",
        just_once=True,
        use_container_width=True,
        key=f"{key_prefix}_mic",
    )
    if not recording:
        return None

    try:
        recognizer = sr.Recognizer()
        audio = sr.AudioData(
            recording["bytes"], recording["sample_rate"], recording["sample_width"]
        )
        question = recognizer.recognize_google(audio)
        st.caption(f"Heard: {question}")
        return question
    except sr.UnknownValueError:
        st.warning("I could not understand that recording. Please try again.")
    except sr.RequestError:
        st.warning(
            "Voice recognition is unavailable right now. Please type your question."
        )
    return None


def _speak_text(text: str) -> None:
    """Speak softly with a likely female browser voice when one is available."""
    components.html(
        f"""
        <script>
            const text = {json.dumps(text)};
            const speak = () => {{
                const voices = window.speechSynthesis.getVoices();
                const preferred = voices.find((voice) =>
                    /female|samantha|zira|susan|karen|google uk english female|veena|heera/i.test(voice.name)
                ) || voices.find((voice) => voice.lang.toLowerCase().startsWith("en-in")) || voices[0];
                const utterance = new SpeechSynthesisUtterance(text);
                utterance.voice = preferred || null;
                utterance.lang = "en-IN";
                utterance.rate = 0.82;
                utterance.pitch = 1.08;
                utterance.volume = 0.72;
                window.speechSynthesis.cancel();
                window.speechSynthesis.speak(utterance);
            }};
            if (window.speechSynthesis.getVoices().length) {{
                speak();
            }} else {{
                window.speechSynthesis.onvoiceschanged = speak;
            }}
        </script>
        """,
        height=0,
    )


def _speak_answer(key_prefix: str, answer: str) -> None:
    """Use the browser's built-in speech synthesis to read an answer aloud."""
    greeting_col, answer_col = st.columns(2)
    if greeting_col.button("🔊 Namaste India", key=f"{key_prefix}_greeting"):
        _speak_text("Namaste India!")
    if answer_col.button("🔊 Read last answer aloud", key=f"{key_prefix}_speak"):
        _speak_text(answer)


def render_chatbot(key_prefix: str = "help_chat") -> None:
    """Render a small offline help chatbot with session-scoped conversation state."""
    messages_key = f"{key_prefix}_messages"
    if messages_key not in st.session_state:
        st.session_state[messages_key] = [("assistant", WELCOME_MESSAGE)]

    st.markdown(CHATBOT_STYLES, unsafe_allow_html=True)
    st.subheader("Help chatbot")
    st.caption("Ask a general question about using the system.")

    quick_questions = [
        "How do I submit a sighting?",
        "How does an officer register a case?",
        "What type of photo or video should I upload?",
        "How does matching work?",
    ]
    st.markdown("**Try a question:**")
    quick_columns = st.columns(2)
    selected_question = None
    for index, question in enumerate(quick_questions):
        column = quick_columns[index % 2]
        if column.button(question, key=f"{key_prefix}_question_{index}"):
            selected_question = question

    voice_question = _voice_question(key_prefix)

    for role, message in st.session_state[messages_key]:
        with st.chat_message(role):
            st.write(message)

    typed_question = st.chat_input(
        "Ask about submissions, cases, matching, or privacy...",
        key=f"{key_prefix}_input",
    )
    question = typed_question or selected_question or voice_question
    if question:
        answer = _intent_response(question)
        st.session_state[messages_key].extend(
            [("user", question), ("assistant", answer)]
        )
        st.rerun()

    if len(st.session_state[messages_key]) > 1:
        _speak_answer(key_prefix, st.session_state[messages_key][-1][1])

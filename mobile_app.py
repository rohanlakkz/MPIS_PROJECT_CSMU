import os
import uuid
import json
import tempfile
from pathlib import Path

import streamlit as st

from pages.helper import db_queries
from pages.helper.chatbot import render_chatbot
from pages.helper.data_models import PublicSubmissions
from pages.helper.utils import (
    image_obj_to_numpy,
    extract_face_mesh_landmarks,
    extract_unique_faces_from_video,
)

RESOURCES_DIR = Path(__file__).resolve().parent / "resources"
RESOURCES_DIR.mkdir(exist_ok=True)

st.set_page_config("Public Submission", initial_sidebar_state="collapsed")

st.markdown(
    """
    <style>
    :root {
        --ink: #17324d;
        --muted: #536777;
        --accent: #0b7285;
        --accent-dark: #075766;
        --tech: #1b9aaa;
        --highlight: #d98e04;
        --line: #d6e1e8;
        --surface: #ffffff;
        --wash: #eef4f6;
    }

    [data-testid="stAppViewContainer"] {
        background-color: #f7fafb;
        background-image:
            linear-gradient(rgba(23, 50, 77, 0.035) 1px, transparent 1px),
            linear-gradient(90deg, rgba(23, 50, 77, 0.035) 1px, transparent 1px),
            linear-gradient(135deg, #eef4f6 0%, #ffffff 62%, #f5f8f9 100%);
        background-size: 34px 34px, 34px 34px, auto;
    }
    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stSidebar"] {
        background: #17324d;
    }
    [data-testid="stSidebar"] * {
        color: #f4f8fa;
    }
    [data-testid="stSidebar"] a {
        border-radius: 8px;
        margin: 0.15rem 0.6rem;
        padding: 0.35rem 0.6rem;
    }
    [data-testid="stSidebar"] a:hover,
    [data-testid="stSidebar"] a[aria-current="page"] {
        background: #0b7285;
        color: #ffffff;
    }
    [data-testid="stMainBlockContainer"] {
        max-width: 1080px;
        padding-top: 2.5rem;
        padding-bottom: 3rem;
    }
    div[data-testid="stIFrame"] {
        background: #ffffff;
        border: 2px solid #9ccbd1;
        border-radius: 12px;
        box-shadow: 0 8px 20px rgba(23, 50, 77, 0.12);
        overflow: hidden;
        padding: 0.3rem;
    }
    .public-hero {
        border-bottom: 1px solid var(--line);
        margin-bottom: 1.5rem;
        padding: 0.25rem 0 1.35rem;
    }
    .public-kicker {
        color: var(--accent);
        font-size: 0.78rem;
        font-weight: 750;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        margin-bottom: 0.5rem;
    }
    .ai-status {
        align-items: center;
        border: 1px solid rgba(27, 154, 170, 0.3);
        border-radius: 999px;
        color: #087f8c;
        display: inline-flex;
        font-size: 0.72rem;
        font-weight: 750;
        gap: 0.45rem;
        letter-spacing: 0.08em;
        margin-bottom: 0.8rem;
        padding: 0.35rem 0.7rem;
        text-transform: uppercase;
    }
    .ai-status::before {
        background: var(--tech);
        border-radius: 50%;
        box-shadow: 0 0 0 3px rgba(27, 154, 170, 0.15);
        content: "";
        height: 0.45rem;
        width: 0.45rem;
    }
    .public-hero h1 {
        color: var(--ink);
        font-size: 3.25rem;
        letter-spacing: -0.03em;
        line-height: 1.05;
        margin: 0;
    }
    .public-hero p {
        color: var(--muted);
        font-size: 1.05rem;
        margin: 0.75rem 0 0;
        max-width: 650px;
    }
    div[data-testid="stRadio"] > label,
    div[data-testid="stFileUploader"] > label,
    div[data-testid="stTextInput"] > label {
        color: var(--ink) !important;
        font-weight: 650;
    }
    div[data-testid="stRadio"] [data-baseweb="radio"],
    div[data-testid="stRadio"] [data-baseweb="radio"] *,
    div[data-testid="stRadio"] p {
        color: var(--ink) !important;
    }
    div[data-testid="stRadio"] {
        background: rgba(255, 255, 255, 0.94);
        border: 1px solid var(--line);
        border-radius: 12px;
        padding: 0.35rem 0.85rem 0.55rem;
        margin-bottom: 1rem;
    }
    div[data-testid="stFileUploader"] section {
        background: rgba(255, 255, 255, 0.94);
        border: 1.5px dashed #86aeb8;
        border-radius: 14px;
        min-height: 155px;
        box-shadow: 0 4px 12px rgba(23, 50, 77, 0.06);
    }
    div[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzoneInstructions"] * {
        color: var(--muted) !important;
    }
    div[data-testid="stTextInput"] input,
    div[data-testid="stTextArea"] textarea {
        border: 1px solid var(--line);
        border-radius: 9px;
        background: var(--surface);
        box-shadow: 0 2px 7px rgba(23, 50, 77, 0.04);
    }
    div[data-testid="stTextInput"] input:focus,
    div[data-testid="stTextArea"] textarea:focus {
        border-color: var(--accent);
        box-shadow: 0 0 0 2px rgba(0, 124, 145, 0.14);
    }
    div[data-testid="stButton"] button,
    button[kind="primaryFormSubmit"] {
        background: #d9f1f4 !important;
        border: 1px solid #8fcbd2 !important;
        border-radius: 9px !important;
        color: var(--ink) !important;
        font-weight: 700 !important;
        min-height: 2.7rem;
    }
    div[data-testid="stButton"] button:hover,
    button[kind="primaryFormSubmit"]:hover {
        background: #b8e3e8 !important;
        border-color: var(--accent) !important;
        color: var(--ink) !important;
    }
    .public-note {
        background: #fff8e6;
        border-left: 3px solid var(--highlight);
        border-radius: 0 10px 10px 0;
        color: var(--muted);
        font-size: 0.9rem;
        margin: 1rem 0 0.5rem;
        padding: 0.75rem 1rem;
    }
    @media (max-width: 700px) {
        [data-testid="stMainBlockContainer"] {
            padding: 1.35rem 1rem 2rem;
        }
        .public-hero h1 { font-size: 2.2rem; }
        div[data-testid="stFileUploader"] section { min-height: 125px; }
    }
    </style>
    <div class="public-hero">
        <div class="public-kicker">Missing Person Identification System</div>
        <div class="ai-status">AI-assisted case intake</div>
        <h1>Report a sighting</h1>
        <p>Share a clear photo or video to help connect a missing person with their family.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

upload_mode = st.radio(
    "Upload type",
    options=["Image", "Video"],
    horizontal=True,
)

st.markdown(
    '<div class="public-note">Your submission is reviewed through the case-matching system. Please share only information you are comfortable submitting.</div>',
    unsafe_allow_html=True,
)

image_col, form_col = st.columns(2)
save_flag = 0
extracted_faces = []  # list of (landmarks, frame_rgb) for video mode
face_mesh = None  # single face for image mode
face_detected = False
unique_id = None
uploaded_file_path = None

# ── Image upload ──────────────────────────────────────────────────────────────
if upload_mode == "Image":
    with image_col:
        image_obj = st.file_uploader(
            "Upload photo", type=["jpg", "jpeg", "png"], key="user_submission_img"
        )
        if image_obj:
            unique_id = str(uuid.uuid4())

            with st.spinner("Processing..."):
                uploaded_file_path = str(RESOURCES_DIR / f"{unique_id}.jpg")
                with open(uploaded_file_path, "wb") as f:
                    f.write(image_obj.read())

                image_obj.seek(0)
                st.image(image_obj, width=200)
                image_obj.seek(0)
                image_numpy = image_obj_to_numpy(image_obj)
                face_mesh = extract_face_mesh_landmarks(image_numpy)

                if face_mesh is None:
                    if uploaded_file_path and os.path.exists(uploaded_file_path):
                        os.remove(uploaded_file_path)
                else:
                    face_detected = True
                    st.success("✅ Face detected.")

    if image_obj and face_detected:
        with form_col.form(key="image_submission_form"):
            sub_name = st.text_input("Your Name *")
            mobile_number = st.text_input("Your Mobile Number * (10 digits)")
            email = st.text_input("Your Email")
            address = st.text_input("Location where person was seen *")
            birth_marks = st.text_input("Birth Marks / Identifying Features")

            submit_bt = st.form_submit_button("Submit")

            if submit_bt:
                errors = []
                if not sub_name.strip():
                    errors.append("❌ Your Name is required.")
                if not mobile_number.strip():
                    errors.append("❌ Mobile Number is required.")
                elif (
                    not mobile_number.strip().isdigit()
                    or len(mobile_number.strip()) != 10
                ):
                    errors.append("❌ Mobile Number must be exactly 10 digits.")
                if not address.strip():
                    errors.append("❌ Location is required.")

                if errors:
                    for err in errors:
                        st.error(err)
                else:
                    details = PublicSubmissions(
                        submitted_by=sub_name.strip(),
                        location=address.strip(),
                        email=email.strip() or None,
                        face_mesh=json.dumps(face_mesh),
                        id=unique_id,
                        mobile=mobile_number.strip(),
                        birth_marks=birth_marks.strip() or None,
                        status="NF",
                    )
                    db_queries.new_public_case(details)
                    save_flag = 1

        if save_flag == 1:
            st.success("✅ Submission received. Thank you!")

# ── Video upload ──────────────────────────────────────────────────────────────
else:
    with image_col:
        video_obj = st.file_uploader(
            "Upload video", type=["mp4", "mov", "avi"], key="user_submission_video"
        )
        if video_obj:
            with st.spinner("Extracting faces from video..."):
                # Save to temp file so OpenCV can read it
                suffix = "." + video_obj.name.rsplit(".", 1)[-1]
                with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                    tmp.write(video_obj.read())
                    tmp_path = tmp.name

                extracted_faces = extract_unique_faces_from_video(tmp_path)
                os.unlink(tmp_path)

                if not extracted_faces:
                    st.error(
                        "❌ No faces detected in the video.\n\n"
                        "**Tips:** ensure the video shows a clear front-facing view "
                        "of the person's face in good lighting."
                    )
                else:
                    st.success(f"✅ Found {len(extracted_faces)} unique face(s).")
                    st.caption("Detected faces:")
                    thumb_cols = st.columns(min(len(extracted_faces), 4))
                    for idx, (_, frame_rgb) in enumerate(extracted_faces):
                        thumb_cols[idx % 4].image(frame_rgb, width=100)

    if extracted_faces:
        with form_col.form(key="video_submission_form"):
            sub_name = st.text_input("Your Name *")
            mobile_number = st.text_input("Your Mobile Number * (10 digits)")
            email = st.text_input("Your Email")
            address = st.text_input("Location where person was seen *")
            birth_marks = st.text_input("Birth Marks / Identifying Features")

            submit_bt = st.form_submit_button(f"Submit {len(extracted_faces)} face(s)")

            if submit_bt:
                errors = []
                if not sub_name.strip():
                    errors.append("❌ Your Name is required.")
                if not mobile_number.strip():
                    errors.append("❌ Mobile Number is required.")
                elif (
                    not mobile_number.strip().isdigit()
                    or len(mobile_number.strip()) != 10
                ):
                    errors.append("❌ Mobile Number must be exactly 10 digits.")
                if not address.strip():
                    errors.append("❌ Location is required.")

                if errors:
                    for err in errors:
                        st.error(err)
                else:
                    count = 0
                    for landmarks, _ in extracted_faces:
                        sub_id = str(uuid.uuid4())
                        details = PublicSubmissions(
                            submitted_by=sub_name.strip(),
                            location=address.strip(),
                            email=email.strip() or None,
                            face_mesh=json.dumps(landmarks),
                            id=sub_id,
                            mobile=mobile_number.strip(),
                            birth_marks=birth_marks.strip() or None,
                            status="NF",
                        )
                        db_queries.new_public_case(details)
                        count += 1
                    st.success(f"✅ {count} submission(s) received. Thank you!")

st.write("---")
render_chatbot("public_help_chat")

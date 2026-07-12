import streamlit as st
import numpy as np
from PIL import Image
from datetime import datetime
import time

from src.pipelines.face_pipeline import get_face_embeddings
from src.pipelines.voice_pipeline import get_voice_embedding
from src.database.db import create_attendance, get_student_subjects


FACE_MATCH_THRESHOLD = 0.6
VOICE_MATCH_THRESHOLD = 0.65


def _save_present(student_id, subject_id):
    log = {
        'student_id': student_id,
        'subject_id': subject_id,
        'timestamp': datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
        'is_present': True,
    }
    create_attendance([log])


@st.dialog("Mark Attendance")
def mark_attendance_dialog(student_data):
    student_id = student_data['student_id']

    subject_nodes = get_student_subjects(student_id)
    if not subject_nodes:
        st.info("You aren't enrolled in any subject yet. Enroll in a subject first.")
        return

    subject_options = {
        f"{n['subjects']['name']} - {n['subjects']['subject_code']}": n['subjects']['subject_id']
        for n in subject_nodes
    }
    selected_label = st.selectbox("Select subject", options=list(subject_options.keys()))
    subject_id = subject_options[selected_label]

    st.divider()

    if 'mark_method' not in st.session_state:
        st.session_state.mark_method = 'picture'

    c1, c2 = st.columns(2)
    with c1:
        t_pic = 'primary' if st.session_state.mark_method == 'picture' else 'tertiary'
        if st.button('Picture', type=t_pic, width='stretch', icon=':material/photo_camera:'):
            st.session_state.mark_method = 'picture'
    with c2:
        t_voice = 'primary' if st.session_state.mark_method == 'voice' else 'tertiary'
        if st.button('Voice', type=t_voice, width='stretch', icon=':material/mic:'):
            st.session_state.mark_method = 'voice'

    st.divider()

    if st.session_state.mark_method == 'picture':
        stored_face = student_data.get('face_embedding')
        if not stored_face:
            st.error("No face profile found. Please re-register with a face photo.")
            return

        photo = st.camera_input("Take a selfie to verify it's you")
        if photo:
            with st.spinner('Verifying your face...'):
                img = np.array(Image.open(photo).convert('RGB'))
                encodings = get_face_embeddings(img)

            if not encodings:
                st.warning('No face detected. Please try again.')
            elif len(encodings) > 1:
                st.warning('Multiple faces detected. Make sure only you are in frame.')
            else:
                distance = np.linalg.norm(np.array(stored_face) - encodings[0])
                if distance <= FACE_MATCH_THRESHOLD:
                    _save_present(student_id, subject_id)
                    st.success('Attendance marked as Present!')
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error("Face didn't match your profile. Attendance not marked.")

    else:
        stored_voice = student_data.get('voice_embedding')
        if not stored_voice:
            st.error("You didn't enroll your voice at registration. Please use Picture instead.")
            return

        audio = st.audio_input('Say a short phrase like "I am present"')
        if audio:
            with st.spinner('Verifying your voice...'):
                new_emb = get_voice_embedding(audio.read())

            if new_emb is None:
                st.error('Could not process your voice. Please try again.')
            else:
                similarity = float(np.dot(np.array(new_emb), np.array(stored_voice)))
                if similarity >= VOICE_MATCH_THRESHOLD:
                    _save_present(student_id, subject_id)
                    st.success('Attendance marked as Present!')
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error("Voice didn't match your profile. Attendance not marked.")

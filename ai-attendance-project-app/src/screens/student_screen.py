import streamlit as st

from src.ui.base_layout import style_background_dashboard, style_base_layout

from src.components.header import header_dashboard
from PIL import Image
import numpy as np
from src.pipelines.face_pipeline import predict_attendance, get_face_embeddings, train_classifier
from src.pipelines.voice_pipeline import get_voice_embedding
from src.database.db import get_all_students, create_student, get_student_subjects, get_student_attendance, unenroll_student_to_subject, check_student_exists, student_login
import time

from src.components.dialog_enroll import enroll_dialog
from src.components.subject_card import subject_card
from src.components.dialog_mark_attendance import mark_attendance_dialog
from src.components.dialog_view_attendance import view_attendance_dialog

def student_dashboard():
    student_data = st.session_state.student_data
    student_id = student_data['student_id']
    c1, c2 = st.columns(2, vertical_alignment='center', gap='xxlarge')
    with c1:
        header_dashboard()
    with c2:
        st.subheader(f"""Welcome, {student_data['name']} """)
        if st.button("Logout", type='secondary', key='loginbackbtn', shortcut="control+backspace"):
            st.session_state['is_logged_in'] = False
            del st.session_state.student_data 
            st.rerun()


    st.space()

    a1, a2, a3 = st.columns(3)
    with a1:
        if st.button('Enroll in Subject', type='primary', width='stretch', icon=':material/library_add:'):
            enroll_dialog()
    with a2:
        if st.button('View Attendance', type='secondary', width='stretch', icon=':material/calendar_month:'):
            view_attendance_dialog(student_id)
    with a3:
        if st.button('Mark Attendance', type='primary', width='stretch', icon=':material/how_to_reg:'):
            mark_attendance_dialog(student_data)

    st.divider()

    st.header('Your Enrolled Subjects')


    with st.spinner('Loading your enrolled subjects..'):
        subjects = get_student_subjects(student_id)
        logs = get_student_attendance(student_id)

    stats_map = {}

    for log in logs:
        sid = log['subject_id']

        if sid not in stats_map:
            stats_map[sid] = {"total":0, "attended": 0}

        stats_map[sid]['total'] +=1

        if log.get('is_present'):
            stats_map[sid]['attended'] += 1


    cols = st.columns(2)
    for i, sub_node in enumerate(subjects):
        sub = sub_node['subjects']
        sid = sub['subject_id']


        stats = stats_map.get(sid,{"total":0, "attended": 0} )
        def footer_buttons(sid=sid, sub=sub):
                if st.button("Unenroll from tihs course", type='tertiary', width='stretch', icon=':material/delete_forever:', key=f"unenroll_{sid}"):
                    unenroll_student_to_subject(student_id, sid)
                    st.toast(f'Unenrolled from {sub['name']} successfully!')
                    st.rerun()

        with cols[i % 2]:

            subject_card(
                name = sub['name'],
                code =sub['subject_code'],
                section = sub['section'],
                stats = [
                    ('📅', 'Total', stats['total']),
                    ('✅', 'Attended', stats['attended']),
                ],
                footer_callback=footer_buttons
            )


def login_student(username, password):
    if not username or not password:
        return False

    student = student_login(username, password)

    if student:
        st.session_state.user_role = 'student'
        st.session_state.student_data = student
        st.session_state.is_logged_in = True
        return True

    return False


def student_screen_login():
    c1, c2 = st.columns(2, vertical_alignment='center', gap='xxlarge')
    with c1:
        header_dashboard()
    with c2:
        if st.button("Go back to Home", type='secondary', key='loginbackbtn', shortcut="control+backspace"):
            st.session_state['login_type'] = None
            st.rerun()

    st.header('Login using password', text_alignment='center')
    st.space()
    st.space()

    student_username = st.text_input("Enter username", placeholder='ananyaroy')
    student_pass = st.text_input("Enter password", type='password', placeholder="Enter password")

    st.divider()

    btnc1, btnc2 = st.columns(2)

    with btnc1:
        if st.button('Login', icon=':material/passkey:', shortcut='control+enter', width='stretch'):
            if login_student(student_username, student_pass):
                st.toast("welcome back!", icon="👋")
                time.sleep(1)
                st.rerun()
            else:
                st.error("Invalid username and password combo")

    with btnc2:
        if st.button('Register Instead', type="primary", icon=':material/passkey:', width='stretch'):
            st.session_state.student_login_type = 'register'

    with st.expander('Or login with Face ID'):
        photo_source = st.camera_input("Position your face in the center", key='student_face_login')

        if photo_source:
            img = np.array(Image.open(photo_source))

            with st.spinner('AI is scanning..'):
                detected, all_ids, num_faces = predict_attendance(img)

                if num_faces == 0:
                    st.warning('Face not found!')
                elif num_faces > 1:
                    st.warning('Multiple faces found')
                elif detected:
                    student_id = list(detected.keys())[0]
                    all_students = get_all_students()
                    student = next((s for s in all_students if s['student_id'] == student_id), None)

                    if student:
                        st.session_state.is_logged_in = True
                        st.session_state.user_role = 'student'
                        st.session_state.student_data = student
                        st.toast(f'Welcome Back {student["name"]}')
                        time.sleep(1)
                        st.rerun()
                else:
                    st.info('Face not recognized! Please register first.')


def register_student(name, username, password, password_confirm, photo_source, audio_data):
    if not name or not username or not password:
        return False, "Name, username and password are required!"
    if password != password_confirm:
        return False, "Password doesn't match"
    if photo_source is None:
        return False, "Please capture your face photo to register"
    if check_student_exists(username):
        return False, "Username already taken"

    img = np.array(Image.open(photo_source))
    encodings = get_face_embeddings(img)

    if not encodings:
        return False, "Couldnt capture your facial features. Please try again."

    face_emb = encodings[0].tolist()

    voice_emb = None
    if audio_data:
        voice_emb = get_voice_embedding(audio_data.read())

    response_data = create_student(name, username, password, face_embedding=face_emb, voice_embedding=voice_emb)

    if not response_data:
        return False, "Unexpected error while creating profile"

    train_classifier()
    st.session_state.is_logged_in = True
    st.session_state.user_role = 'student'
    st.session_state.student_data = response_data[0]
    return True, f"Profile Created! Hi {name}!"


def student_screen_register():
    c1, c2 = st.columns(2, vertical_alignment='center', gap='xxlarge')
    with c1:
        header_dashboard()
    with c2:
        if st.button("Go back to Home", type='secondary', key='loginbackbtn', shortcut="control+backspace"):
            st.session_state['login_type'] = None
            st.rerun()

    st.header('Register your student profile')
    st.space()
    st.space()

    new_name = st.text_input("Enter your name", placeholder='E.g. Hamza Rizvi')
    student_username = st.text_input("Choose a username", placeholder='hamzarizvi')
    student_pass = st.text_input("Choose a password", type='password', placeholder="Enter password")
    student_pass_confirm = st.text_input("Confirm your password", type='password', placeholder="Re-enter password")

    st.subheader('Face Enrollment')
    st.info('Capture your face so the AI can mark your attendance')
    photo_source = st.camera_input("Position your face in the center")

    st.subheader('Optional : Voice Enrollment')
    st.info("Enroll your voice for voice only attendance")

    audio_data = None
    try:
        audio_data = st.audio_input('Record a short phrase like I am present, My name is Akash.')
    except Exception:
        st.error('Audio Data failed!')

    st.divider()

    btnc1, btnc2 = st.columns(2)

    with btnc1:
        if st.button('Register now', type='primary', icon=':material/passkey:', shortcut='control+enter', width='stretch'):
            with st.spinner('Creating profile..'):
                success, message = register_student(new_name, student_username, student_pass, student_pass_confirm, photo_source, audio_data)
            if success:
                st.success(message)
                time.sleep(1)
                st.rerun()
            else:
                st.error(message)

    with btnc2:
        if st.button('Login Instead', type="primary", icon=':material/passkey:', width='stretch'):
            st.session_state.student_login_type = 'login'


def student_screen():

    style_background_dashboard()
    style_base_layout()

    if "student_data" in st.session_state:
        student_dashboard()
        return

    if 'student_login_type' not in st.session_state or st.session_state.student_login_type == 'login':
        student_screen_login()
    elif st.session_state.student_login_type == 'register':
        student_screen_register()
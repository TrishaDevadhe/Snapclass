
import os

import streamlit as st
from PIL import Image

from src.screens.home_screen import home_screen
from src.screens.teacher_screen import teacher_screen
from src.screens.student_screen import student_screen

from src.components.dialog_auto_enroll import auto_enroll_dialog

_LOGO_PATH = os.path.join(os.path.dirname(__file__), 'assets', 'app-logo.png')

def main():
    page_icon = Image.open(_LOGO_PATH) if os.path.exists(_LOGO_PATH) else "📸"
    st.set_page_config(
        page_title='AI Attendance - Making Attendance faster using AI',
        page_icon=page_icon
    )
    if 'login_type' not in st.session_state:
        st.session_state['login_type'] = None

    match st.session_state['login_type']:
        case 'teacher':
            teacher_screen()

        case 'student':
            student_screen()
        
        case None:
            home_screen()


    join_code = st.query_params.get('join-code')
    if join_code:
        if st.session_state.login_type != 'student':
            st.session_state.login_type = 'student'
            st.rerun()
        if st.session_state.get('is_logged_in') and st.session_state.get('user_role') == 'student':
            auto_enroll_dialog(join_code)
main()
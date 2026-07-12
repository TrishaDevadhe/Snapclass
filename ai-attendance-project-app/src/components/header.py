import base64
import os

import streamlit as st

_LOGO_PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'assets', 'app-logo.png')


@st.cache_data
def _encode_logo(_cache_key):
    try:
        with open(_LOGO_PATH, 'rb') as f:
            return "data:image/png;base64," + base64.b64encode(f.read()).decode()
    except FileNotFoundError:
        return "https://placehold.co/100x100?text=Logo"


def _logo_data_uri():
    cache_key = os.path.getmtime(_LOGO_PATH) if os.path.exists(_LOGO_PATH) else 0
    return _encode_logo(cache_key)


def header_home():

    logo_url = _logo_data_uri()
    
    st.markdown(f"""
        <div style="display:flex; flex-direction:column; align-items:center; justify-content:center; margin-bottom:30px; margin-top:30px">
            <img src='{logo_url}' style='height:100px;' />
            <h1 style='text-align:center; color:#E0E3FF'>AI<br/>ATTENDANCE</h1>
        </div>   
                
                """, unsafe_allow_html=True)


def header_dashboard():

    logo_url = _logo_data_uri()
    
    st.markdown(f"""
        <div style="display:flex; align-items:center; justify-content:center; gap:10px">
            <img src='{logo_url}' style='height:85px;' />
            <h2 style='text-align:left; color:#5865F2'>AI<br/>ATTENDANCE</h1>
        </div>   
                
                """, unsafe_allow_html=True)

import streamlit as st
import os

st.set_page_config(page_title="Local Python Jukebox", page_icon="🎵", layout="wide")

st.title("🎵 Local System Audio Jukebox")
st.caption("Browse your private machine directories, select audio files, and render a live HTML5 audio player interface.")

if "folder_path" not in st.session_state:
    st.session_state.folder_path = ""


col1, col2 = st.columns([1, 2], gap="large")

with col1:
    st.subheader("📁 Directory configuration")
    st.markdown("Provide the exact system pathway pointing to your local track catalog directory.")
    
    # Text input field for the user to type or paste their folder path
    input_path = st.text_input(
        "Enter Folder Path:", 
        value=st.session_state.folder_path,
        placeholder="e.g., C:\\Users\\Sahil\\Music"
    )
    
    scan_btn = st.button("🔍 Scan Directory for Audio", type="primary")

with col2:
    st.subheader("🎶 Track Queue & Media Player")
    
    if scan_btn and input_path.strip():
        clean_path = input_path.strip().strip('"').strip("'")
        
        if os.path.exists(clean_path):
            st.session_state.folder_path = clean_path
            st.toast("Directory scanned successfully!", icon="📂")
        else:
            st.error(f"❌ Path invalid or missing. Could not locate directory layout: `{clean_path}`")

    if st.session_state.folder_path:
        current_dir = str(st.session_state.folder_path)
        
        valid_tracks = []
        for filename in os.listdir(current_dir):
            if filename.lower().endswith(('.mp3', '.wav', '.ogg', '.m4a')):
                valid_tracks.append(filename)
        
        if valid_tracks:
            st.success(f"Found **{len(valid_tracks)}** compatible audio files in: `{current_dir}`")
            
            
            selected_filename = st.selectbox("🎯 Pick a track to play:", valid_tracks)
            
            full_audio_path = os.path.join(str(current_dir), str(selected_filename))
            
            with open(full_audio_path, "rb") as audio_file:
                audio_bytes = audio_file.read()
            
            st.markdown("---")
            st.markdown(f"### 🎛️ Now Streaming: `{selected_filename}`")
            st.audio(audio_bytes, format="audio/mp3")
            
        else:
            st.warning(f"⚠️ Directory structure open, but no compatible audio files (.mp3, .wav) found inside: `{current_dir}`")
    else:
        st.info("👈 Enter a system folder path in the left panel and click scan to initialize your personal music vault queue.")

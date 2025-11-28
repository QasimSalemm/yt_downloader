import streamlit as st
import os
import requests
import tempfile
from pytubefix import YouTube, Playlist
from pytubefix.exceptions import VideoUnavailable
import clipboard_component

# ------------------------------
# Helpers
# ------------------------------

def safe_name(text: str):
    allowed = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_ "
    return "".join(c if c in allowed else "_" for c in text)

def download_temp(video):
    """Download a video to a temporary file and return the temp file path."""
    temp_dir = tempfile.gettempdir()
    filename = safe_name(video.title) + ".mp4"
    filepath = os.path.join(temp_dir, filename)

    stream = video.streams.get_highest_resolution()
    url = stream.url

    response = requests.get(url, stream=True)
    total_size = int(response.headers.get("content-length", 0))

    downloaded = 0
    bar = st.progress(0)

    with open(filepath, "wb") as f:
        for chunk in response.iter_content(chunk_size=10240):
            if chunk:
                f.write(chunk)
                downloaded += len(chunk)
                if total_size > 0:
                    bar.progress(min(downloaded / total_size, 1.0))

    return filepath


# ------------------------------
# UI
# ------------------------------

st.set_page_config(page_title="Simple YouTube Downloader", page_icon="⬇️")
st.title("⬇️ Simple YouTube Downloader")

st.write("Paste a **YouTube Video or Playlist URL** below.")

# Clipboard Paste Button
clipboard_url = clipboard_component.paste_component(
    "📋 Paste URL",
    styles={
        "borderColor": "#FF4B4B",
        "hoverBackgroundColor": "#FF4B4B",
        "backgroundColor": "white",
        "textColor": "#FF4B4B",
        "borderRadius": "4px",
        "padding": "8px 16px",
    },
)

if "yt_url" not in st.session_state:
    st.session_state["yt_url"] = ""

if clipboard_url:
    st.session_state["yt_url"] = clipboard_url.strip()
    st.toast("URL pasted!", icon="📋")

url = st.text_input(
    "YouTube URL",
    value=st.session_state["yt_url"],
    placeholder="https://youtu.be/xxxx"
)

# ------------------------------
# DOWNLOAD BUTTON
# ------------------------------

if st.button("⬇️ Download"):
    if not url:
        st.error("Please enter a valid URL.")
    else:
        try:
            # ------------------------------
            # PLAYLIST
            # ------------------------------
            if "playlist" in url.lower():
                playlist = Playlist(url)
                st.info(f"Playlist: **{playlist.title}** ({len(playlist)} videos)")

                for index, video in enumerate(playlist.videos, start=1):
                    st.write(f"Downloading {index}/{len(playlist)}: **{video.title}**...")

                    filepath = download_temp(video)
                    filename = os.path.basename(filepath)

                    with open(filepath, "rb") as f:
                        st.download_button(
                            label=f"Download Video {index}",
                            data=f,
                            file_name=filename,
                            mime="video/mp4",
                        )

                    # Delete file after offering button
                    if os.path.exists(filepath):
                        os.remove(filepath)

                st.toast("🎉 Playlist ready for download!", icon="🎉")

            # ------------------------------
            # SINGLE VIDEO
            # ------------------------------
            else:
                yt = YouTube(url)
                st.info(f"Video: **{yt.title}**")

                filepath = download_temp(yt)
                filename = os.path.basename(filepath)

                with open(filepath, "rb") as f:
                    st.download_button(
                        label="Download Video",
                        data=f,
                        file_name=filename,
                        mime="video/mp4",
                    )

                # Remove temp file after button appears
                if os.path.exists(filepath):
                    os.remove(filepath)

                st.toast("🎉 Video ready for download!", icon="🎉")

        except VideoUnavailable:
            st.error("Video is unavailable or removed.")
        except Exception as e:
            st.error(f"Error: {e}")

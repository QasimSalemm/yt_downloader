import streamlit as st
import os
import requests
import tempfile
import re
from typing import Optional, List, Dict, Any
from pytubefix import YouTube, Playlist
from pytubefix.exceptions import VideoUnavailable, RegexMatchError
import clipboard_component

# ------------------------------
# Configuration & Setup
# ------------------------------

st.set_page_config(
    page_title="Simple YouTube Downloader",
    page_icon="⬇️",
    layout="centered"
)

# ------------------------------
# Helpers
# ------------------------------

def safe_name(text: str) -> str:
    """
    Sanitize a string to be safe for use as a filename.
    
    Args:
        text: The string to sanitize.
        
    Returns:
        A sanitized string containing only alphanumeric characters, underscores, and spaces.
    """
    # Keep only alphanumeric, underscores, hyphens, and spaces
    return re.sub(r'[^\w\s-]', '', text).strip()

def download_video_to_temp(video: YouTube) -> Optional[str]:
    """
    Download a video to a temporary file and return the temp file path.
    
    Args:
        video: The pytubefix YouTube object.
        
    Returns:
        The absolute path to the downloaded temporary file, or None if failed.
    """
    try:
        temp_dir = tempfile.gettempdir()
        filename = f"{safe_name(video.title)}.mp4"
        filepath = os.path.join(temp_dir, filename)

        # Get highest resolution progressive stream (usually 720p for free tier)
        # or just highest resolution available
        stream = video.streams.get_highest_resolution()
        if not stream:
            st.error(f"No suitable stream found for '{video.title}'")
            return None
            
        url = stream.url

        response = requests.get(url, stream=True)
        
        # Check for HTTP errors (e.g., 403 Forbidden)
        if response.status_code != 200:
            st.error(f"Failed to download '{video.title}'. HTTP Status: {response.status_code}")
            return None

        total_size = int(response.headers.get("content-length", 0))
        
        # Check if content length is suspiciously small (e.g., < 1KB)
        if total_size > 0 and total_size < 1024:
             st.error(f"Download failed for '{video.title}'. File too small ({total_size} bytes), likely blocked.")
             return None

        downloaded = 0
        progress_text = f"Downloading: {video.title}"
        my_bar = st.progress(0, text=progress_text)

        with open(filepath, "wb") as f:
            for chunk in response.iter_content(chunk_size=10240):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)
                    if total_size > 0:
                        my_bar.progress(min(downloaded / total_size, 1.0), text=progress_text)
        
        my_bar.empty() # Clear progress bar on completion
        
        # Final check on file size
        if os.path.getsize(filepath) < 1024:
             st.error(f"Download failed for '{video.title}'. Saved file is empty or too small.")
             return None
             
        return filepath
    except Exception as e:
        st.error(f"Error downloading '{video.title}': {str(e)}")
        return None

def init_session_state():
    """Initialize Streamlit session state variables."""
    if "yt_url" not in st.session_state:
        st.session_state["yt_url"] = ""
    if "video_info" not in st.session_state:
        st.session_state["video_info"] = None # Dict with title, thumbnail, type (video/playlist), object
    if "downloaded_files" not in st.session_state:
        st.session_state["downloaded_files"] = [] # List of dicts: {path, name, mime}

def reset_app():
    """Reset the app state and clear downloaded files."""
    # Cleanup old files
    if st.session_state.get("downloaded_files"):
        for file_data in st.session_state["downloaded_files"]:
            if os.path.exists(file_data["path"]):
                try:
                    os.remove(file_data["path"])
                except OSError:
                    pass
    
    st.session_state["yt_url"] = ""
    st.session_state["video_info"] = None
    st.session_state["downloaded_files"] = []
    st.rerun()

# ------------------------------
# Main Application
# ------------------------------

def main():
    init_session_state()

    st.title("⬇️ Simple YouTube Downloader")
    st.markdown("Easily download YouTube videos and playlists.")

    # ------------------------------
    # 1. Input Section
    # ------------------------------
    
    st.info("💡 **Note:** If the 'Paste URL' button doesn't work, please use `Ctrl+V` (or `Cmd+V`) to paste the URL manually.")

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
    
    if clipboard_url:
        st.session_state["yt_url"] = clipboard_url.strip()
        st.toast("URL pasted!", icon="📋")

    url_input = st.text_input(
        "YouTube URL",
        value=st.session_state["yt_url"],
        placeholder="https://youtu.be/xxxx",
        key="url_input_widget"
    )
    
    # Sync input widget with session state if changed manually
    if url_input != st.session_state["yt_url"]:
        st.session_state["yt_url"] = url_input

    # ------------------------------
    # 2. Preview Section
    # ------------------------------
    
    if st.button("🔍 Check Video/Playlist"):
        if not st.session_state["yt_url"]:
            st.warning("Please enter a URL first.")
        else:
            try:
                url = st.session_state["yt_url"]
                with st.spinner("Fetching metadata..."):
                    if "playlist" in url.lower():
                        pl = Playlist(url)
                        # Trigger property access to check validity
                        _ = pl.title 
                        st.session_state["video_info"] = {
                            "type": "playlist",
                            "title": pl.title,
                            "count": len(pl.videos),
                            "object": pl
                        }
                    else:
                        yt = YouTube(url)
                        # Trigger property access to check validity
                        _ = yt.title
                        st.session_state["video_info"] = {
                            "type": "video",
                            "title": yt.title,
                            "thumbnail": yt.thumbnail_url,
                            "object": yt
                        }
                    # Clear previous downloads if new search
                    st.session_state["downloaded_files"] = []
                    
            except (VideoUnavailable, RegexMatchError):
                st.error("Invalid URL or video unavailable.")
                st.session_state["video_info"] = None
            except Exception as e:
                st.error(f"An error occurred: {e}")
                st.session_state["video_info"] = None

    # Display Preview
    if st.session_state["video_info"]:
        info = st.session_state["video_info"]
        st.divider()
        
        if info["type"] == "video":
            col1, col2 = st.columns([1, 2])
            with col1:
                st.image(info["thumbnail"], use_container_width=True)
            with col2:
                st.subheader(info["title"])
                st.caption("Ready to process.")
                
        elif info["type"] == "playlist":
            st.subheader(f"Playlist: {info['title']}")
            st.caption(f"{info['count']} videos found.")

        # ------------------------------
        # 3. Process Section
        # ------------------------------
        
        # Only show "Prepare Download" if we haven't processed yet
        if not st.session_state["downloaded_files"]:
            st.warning("⚠️ **Cloud Deployment Note:** YouTube often blocks downloads from cloud servers (like Streamlit Community Cloud). If the download fails or produces an empty file, please run this app locally.")
            
            if st.button("⚙️ Prepare Download"):
                with st.spinner("Downloading media to server..."):
                    files_ready = []
                    
                    if info["type"] == "video":
                        yt = info["object"]
                        path = download_video_to_temp(yt)
                        if path:
                            files_ready.append({
                                "path": path,
                                "name": os.path.basename(path),
                                "mime": "video/mp4"
                            })
                            
                    elif info["type"] == "playlist":
                        pl = info["object"]
                        progress_bar = st.progress(0, text="Processing Playlist...")
                        total = len(pl.videos)
                        
                        for i, video in enumerate(pl.videos):
                            path = download_video_to_temp(video)
                            if path:
                                files_ready.append({
                                    "path": path,
                                    "name": os.path.basename(path),
                                    "mime": "video/mp4"
                                })
                            progress_bar.progress((i + 1) / total, text=f"Processed {i+1}/{total}")
                        progress_bar.empty()

                    if files_ready:
                        st.session_state["downloaded_files"] = files_ready
                        st.toast("Download preparation complete!", icon="✅")
                        st.rerun() # Rerun to show download buttons
                    else:
                        st.error("Failed to prepare any files. This is likely due to YouTube blocking the server's IP.")

    # ------------------------------
    # 4. Download Section
    # ------------------------------
    
    if st.session_state["downloaded_files"]:
        st.divider()
        st.success("Files are ready for download!")
        
        for file_data in st.session_state["downloaded_files"]:
            with open(file_data["path"], "rb") as f:
                st.download_button(
                    label=f"⬇️ Download {file_data['name']}",
                    data=f,
                    file_name=file_data["name"],
                    mime=file_data["mime"],
                    key=file_data["path"] # Unique key
                )
        
        st.divider()
        if st.button("🔄 Start Over"):
            reset_app()

if __name__ == "__main__":
    main()

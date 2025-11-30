# Simple YouTube Downloader

A robust and user-friendly web application built with Streamlit to download YouTube videos and playlists.

## Features

-   **Video & Playlist Support**: Download individual videos or entire playlists.
-   **Clipboard Integration**: Easily paste URLs directly from your clipboard.
-   **Preview**: View video thumbnails and titles before downloading.
-   **Progress Tracking**: Real-time progress bars for downloads.
-   **Secure**: Downloads are processed securely and temporary files are cleaned up automatically.

## Installation

1.  **Clone the repository:**
    ```bash
    git clone <repository_url>
    cd ytdownloader
    ```

2.  **Install dependencies:**
    It is recommended to use a virtual environment.
    ```bash
    pip install -r requirements.txt
    ```

## Usage

1.  **Run the application:**
    ```bash
    streamlit run streamlit_app.py
    ```

2.  **Download Videos:**
    -   Open the provided local URL (usually `http://localhost:8501`).
    -   Paste a YouTube URL into the input field or use the "Paste URL" button.
    -   Click **"🔍 Check Video/Playlist"** to preview.
    -   Click **"⚙️ Prepare Download"** to process the video(s).
    -   Once ready, click the **"⬇️ Download"** button(s) to save the file(s) to your device.

## Troubleshooting

-   **"Video Unavailable"**: The video might be private, age-restricted, or removed.
-   **Download Fails**: Ensure you have a stable internet connection. Some high-resolution streams might take longer to process.
-   **App Crashes**: Check the terminal for error logs. Ensure all dependencies are installed correctly.

## Deployment

This app is ready to be deployed on [Streamlit Community Cloud](https://streamlit.io/cloud).
1.  Push your code to GitHub.
2.  Connect your repository to Streamlit Cloud.
3.  Deploy!

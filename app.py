
import shutil
from pathlib import Path
from urllib.parse import urlparse

import streamlit as st
import yt_dlp


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="YouTube Media Downloader",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

DOWNLOAD_DIR = Path("downloads")
DOWNLOAD_DIR.mkdir(exist_ok=True)


# ==================================================
# CUSTOM DESIGN
# ==================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

.stApp {
    background: #080d1b;
    color: #ffffff;
    font-family: 'Inter', sans-serif;
}

.block-container {
    max-width: 1200px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* All normal text */

.stApp,
.stApp p,
.stApp label,
.stApp span,
.stApp div {
    color: #f1f5ff;
}

/* HERO */

.hero-box {
    background: linear-gradient(135deg, #19284d, #101a35, #242052);
    border: 1px solid #35466d;
    border-radius: 22px;
    padding: 45px;
    margin-bottom: 30px;
    box-shadow: 0 15px 40px rgba(0,0,0,0.3);
}

.hero-label {
    color: #40dfff !important;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 2px;
    margin-bottom: 15px;
}

.hero-title {
    color: #ffffff !important;
    font-size: 43px;
    font-weight: 900;
    line-height: 1.2;
    margin-bottom: 15px;
}

.hero-description {
    color: #c5d1e8 !important;
    font-size: 15px;
    line-height: 1.8;
}

.hero-status {
    color: #4ade80 !important;
    font-size: 12px;
    font-weight: 800;
    margin-top: 20px;
}

/* SECTION HEADINGS */

.section-heading {
    color: #ffffff !important;
    font-size: 23px;
    font-weight: 800;
    margin-top: 25px;
    margin-bottom: 15px;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: #101a30;
    border-right: 1px solid #293b5d;
}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label {
    color: #ffffff !important;
}

/* INPUTS */

.stTextInput input {
    background: #172440 !important;
    color: #ffffff !important;
    border: 1px solid #526486 !important;
}

.stTextInput input::placeholder {
    color: #aab8d0 !important;
}

.stSelectbox div[data-baseweb="select"] {
    background: #172440 !important;
    color: #ffffff !important;
}

/* BUTTONS */

.stButton button,
.stDownloadButton button {
    background: linear-gradient(90deg, #6558f5, #168de5) !important;
    color: #ffffff !important;
    border: 1px solid #7b8cff !important;
    border-radius: 10px !important;
    font-weight: 800 !important;
    min-height: 42px;
}

.stButton button p,
.stDownloadButton button p,
.stDownloadButton button span {
    color: #ffffff !important;
}

.stButton button:hover,
.stDownloadButton button:hover {
    border-color: #ffffff !important;
    box-shadow: 0 5px 20px rgba(40,150,255,0.3);
}

/* STATUS BOXES */

[data-testid="stAlert"] {
    border-radius: 12px;
}

[data-testid="stAlert"] p {
    color: #ffffff !important;
}

/* CHECKBOX */

.stCheckbox label,
.stCheckbox label p {
    color: #ffffff !important;
}

/* FOOTER */

.footer-text {
    color: #aab8d2 !important;
    text-align: center;
    font-size: 12px;
    padding: 25px 0;
    border-top: 1px solid #293753;
}

hr {
    border-color: #293753;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def valid_youtube_url(url):
    try:
        parsed = urlparse(url)
        host = parsed.netloc.lower().removeprefix("www.")

        return (
            host in ["youtube.com", "m.youtube.com", "youtu.be"]
            and parsed.scheme in ["http", "https"]
        )
    except Exception:
        return False


def base_options():
    return {
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "outtmpl": str(DOWNLOAD_DIR / "%(title).150s.%(ext)s")
    }


def duration_text(seconds):
    if not seconds:
        return "Unknown"

    minutes, seconds = divmod(int(seconds), 60)
    hours, minutes = divmod(minutes, 60)

    if hours:
        return f"{hours:02}:{minutes:02}:{seconds:02}"

    return f"{minutes:02}:{seconds:02}"


def extract_info(url):
    options = base_options()
    options["skip_download"] = True

    with yt_dlp.YoutubeDL(options) as ydl:
        return ydl.extract_info(url, download=False)


def get_resolutions(info):
    resolutions = set()

    for fmt in info.get("formats", []):
        height = fmt.get("height")

        if height:
            resolutions.add(int(height))

    return sorted(resolutions, reverse=True)


def make_progress_hook(progress, status):
    def hook(data):

        if data["status"] == "downloading":

            total = (
                data.get("total_bytes")
                or data.get("total_bytes_estimate")
            )

            downloaded = data.get("downloaded_bytes", 0)

            if total:
                progress.progress(min(downloaded / total, 1.0))

            status.info(
                f"Downloading: {data.get('_percent_str', '')} "
                f"| Speed: {data.get('_speed_str', '')}"
            )

        elif data["status"] == "finished":

            progress.progress(1.0)
            status.info("Processing downloaded file...")

    return hook


def download_media(url, media_type, resolution, progress, status):
    options = base_options()
    options["progress_hooks"] = [
        make_progress_hook(progress, status)
    ]

    if media_type == "Video":

        if resolution == "Best available":
            options["format"] = "bestvideo+bestaudio/best"
        else:
            height = int(resolution.replace("p", ""))
            options["format"] = (
                f"bestvideo[height<={height}]+bestaudio/"
                f"best[height<={height}]/best"
            )

        if shutil.which("ffmpeg"):
            options["merge_output_format"] = "mp4"

    else:

        options["format"] = "bestaudio/best"

        if shutil.which("ffmpeg"):
            options["postprocessors"] = [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192"
            }]

    with yt_dlp.YoutubeDL(options) as ydl:
        ydl.download([url])


# ==================================================
# HERO SECTION
# Native Streamlit text: no HTML heading or paragraph tags
# ==================================================

with st.container(border=True):

    st.caption("PREMIUM MEDIA UTILITY")

    st.title("YouTube Media Downloader")

    st.write(
        "Inspect media formats, choose your preferred quality, "
        "and save content you own or are authorized to download."
    )

    st.success("● SYSTEM READY")


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.title("🎬 Media Utility")
    st.caption("Personal media manager")

    st.divider()

    st.subheader("System Status")

    if shutil.which("ffmpeg"):
        st.success("FFmpeg Available")
    else:
        st.error("FFmpeg Not Detected")

    st.divider()

    st.subheader("Features")

    st.write("✓ Video downloading")
    st.write("✓ Audio downloading")
    st.write("✓ Quality selection")
    st.write("✓ Download progress")
    st.write("✓ File management")


# ==================================================
# DOWNLOAD INTERFACE
# ==================================================

st.subheader("Download Media")

url = st.text_input(
    "YouTube Video URL",
    placeholder="Paste your YouTube link here..."
)

authorized = st.checkbox(
    "I own this content or have permission to download it."
)

if st.button("🔍 Inspect Video"):

    if not url.strip():
        st.error("Please enter a YouTube URL.")

    elif not valid_youtube_url(url):
        st.error("Please enter a valid YouTube URL.")

    elif not authorized:
        st.warning("Please confirm download authorization.")

    else:

        try:

            with st.spinner("Inspecting video information..."):
                info = extract_info(url)

            st.session_state["video_info"] = info
            st.session_state["video_url"] = url

            st.success("Video information loaded successfully.")

        except Exception as error:
            st.error(f"Inspection failed: {error}")


# ==================================================
# VIDEO INFORMATION
# ==================================================

if "video_info" in st.session_state:

    info = st.session_state["video_info"]

    st.subheader("Video Information")

    col1, col2 = st.columns([1, 2])

    with col1:

        thumbnail = info.get("thumbnail")

        if thumbnail:
            st.image(thumbnail, use_container_width=True)

    with col2:

        st.markdown(f"**{info.get('title', 'Unknown Title')}**")

        st.write(f"Channel: {info.get('channel', 'Unknown')}")
        st.write(f"Duration: {duration_text(info.get('duration'))}")
        st.write(f"Views: {info.get('view_count', 'Unknown')}")

    # FORMAT INFORMATION

    st.subheader("Available Qualities")

    resolutions = get_resolutions(info)

    if resolutions:
        st.write(" | ".join(f"{h}p" for h in resolutions))
    else:
        st.info("No resolution information available.")

    # DOWNLOAD SETTINGS

    st.subheader("Download Settings")

    media_type = st.selectbox(
        "Select Media Type",
        ["Video", "Audio"]
    )

    resolution_options = ["Best available"] + [
        f"{height}p" for height in resolutions
    ]

    if media_type == "Video":

        selected_resolution = st.selectbox(
            "Select Video Quality",
            resolution_options
        )

    else:

        selected_resolution = "Best available"

        if not shutil.which("ffmpeg"):
            st.warning("Install FFmpeg to convert audio to MP3.")

    # DOWNLOAD ACTION

    if st.button("⬇️ Download Now"):

        progress = st.progress(0)
        status = st.empty()

        try:

            download_media(
                st.session_state["video_url"],
                media_type,
                selected_resolution,
                progress,
                status
            )

            status.success("Download completed successfully!")
            st.balloons()

        except Exception as error:
            status.error(f"Download failed: {error}")


# ==================================================
# DOWNLOADED FILES
# ==================================================

st.divider()

st.subheader("Downloaded Files")

files = sorted(
    [f for f in DOWNLOAD_DIR.iterdir() if f.is_file()],
    key=lambda f: f.stat().st_mtime,
    reverse=True
)

if files:

    for file in files:

        col1, col2 = st.columns([3, 1])

        with col1:

            st.write(f"📁 {file.name}")

            size = file.stat().st_size / (1024 * 1024)

            st.caption(f"File size: {size:.2f} MB")

        with col2:

            with open(file, "rb") as f:
                file_data = f.read()

            st.download_button(
                label="⬇ Download",
                data=file_data,
                file_name=file.name,
                key=f"download_{file.name}"
            )

else:

    st.info("No downloaded files yet.")


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.caption(
    "YouTube Media Downloader | Download responsibly "
    "and respect copyright."
)

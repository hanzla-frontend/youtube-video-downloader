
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
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)


# ==================================================
# SESSION STATE
# ==================================================

if "video_info" not in st.session_state:
    st.session_state.video_info = None

if "video_url" not in st.session_state:
    st.session_state.video_url = ""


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

[data-testid="stSidebar"] {
    background: #101a30;
    border-right: 1px solid #293b5d;
}

.stApp p,
.stApp label,
.stApp span {
    color: #f1f5ff;
}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label {
    color: #ffffff !important;
}

.stTextInput input {
    background: #172440 !important;
    color: #ffffff !important;
    border: 1px solid #526486 !important;
}

.stTextInput input::placeholder {
    color: #aab8d0 !important;
}

.stSelectbox div[data-baseweb="select"] {
    background: #172440;
    color: #ffffff;
}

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
.stDownloadButton button p {
    color: #ffffff !important;
}

.stButton button:hover,
.stDownloadButton button:hover {
    border-color: #ffffff !important;
    box-shadow: 0 5px 20px rgba(40,150,255,0.3);
}

[data-testid="stAlert"] {
    border-radius: 12px;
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
        parsed = urlparse(url.strip())

        host = (parsed.hostname or "").lower()

        allowed_hosts = {
            "youtube.com",
            "www.youtube.com",
            "m.youtube.com",
            "youtu.be",
            "www.youtu.be"
        }

        return (
            parsed.scheme in ("http", "https")
            and host in allowed_hosts
        )

    except Exception:
        return False


def base_options():

    return {
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "socket_timeout": 30,
        "retries": 3,
        "fragment_retries": 3,
        "windowsfilenames": True,
        "outtmpl": str(
            DOWNLOAD_DIR / "%(title).150s.%(ext)s"
        )
    }


def duration_text(seconds):

    if seconds is None:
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

        if height and fmt.get("vcodec") != "none":
            resolutions.add(int(height))

    return sorted(resolutions, reverse=True)


# ==================================================
# DOWNLOAD PROGRESS
# ==================================================

def make_progress_hook(progress, status):

    def hook(data):

        if data["status"] == "downloading":

            total = (
                data.get("total_bytes")
                or data.get("total_bytes_estimate")
            )

            downloaded = data.get("downloaded_bytes", 0)

            if total:
                percentage = min(downloaded / total, 1.0)
                progress.progress(percentage)

            percent = data.get("_percent_str", "")
            speed = data.get("_speed_str", "")

            status.info(
                f"Downloading: {percent} | Speed: {speed}"
            )

        elif data["status"] == "finished":

            progress.progress(1.0)
            status.info("Processing downloaded media...")

    return hook


# ==================================================
# DOWNLOAD FUNCTION WITH FORMAT FALLBACK
# ==================================================

def download_media(
    url,
    media_type,
    resolution,
    progress,
    status
):

    ffmpeg_available = shutil.which("ffmpeg") is not None

    options = base_options()

    options["progress_hooks"] = [
        make_progress_hook(progress, status)
    ]

    # Select preferred format

    if media_type == "Video":

        if resolution == "Best available":

            if ffmpeg_available:
                selected_format = "bestvideo+bestaudio/best"
            else:
                selected_format = "best"

        else:

            height = int(resolution.replace("p", ""))

            if ffmpeg_available:

                selected_format = (
                    f"bestvideo[height<={height}]+bestaudio/"
                    f"best[height<={height}]/best"
                )

            else:

                selected_format = (
                    f"best[height<={height}]/best"
                )

    else:

        selected_format = "bestaudio/best"

    # First attempt: preferred format
    # Second attempt: best available single-file format

    format_attempts = [selected_format]

    if media_type == "Video":
        if selected_format != "best":
            format_attempts.append("best")
    else:
        format_attempts = ["bestaudio/best"]

    if media_type == "Audio" and ffmpeg_available:

        options["postprocessors"] = [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192"
        }]

    if media_type == "Video" and ffmpeg_available:
        options["merge_output_format"] = "mp4"

    last_error = None

    for attempt, format_selector in enumerate(format_attempts):

        try:

            options["format"] = format_selector

            if attempt == 0:
                status.info("Trying your selected quality...")
            else:
                status.warning(
                    "Selected quality unavailable. "
                    "Trying the best available alternative..."
                )

            with yt_dlp.YoutubeDL(options) as ydl:
                ydl.download([url])

            return

        except yt_dlp.utils.DownloadError as error:

            last_error = error

            if attempt == len(format_attempts) - 1:
                break

    raise RuntimeError(
        "Unable to download this media. "
        "The requested formats may be unavailable, "
        "or YouTube may be restricting access. "
        f"Details: {last_error}"
    )


# ==================================================
# HERO SECTION
# ==================================================

with st.container(border=True):

    st.caption("PREMIUM MEDIA UTILITY")

    st.title("🎬 YouTube Media Downloader")

    st.write(
        "Inspect media information, choose your preferred "
        "quality, and download content you own or are "
        "authorized to download."
    )

    st.success("● SYSTEM READY")


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.title("🎬 Media Utility")

    st.caption("Personal Media Manager")

    st.divider()

    st.subheader("System Status")

    if shutil.which("ffmpeg"):
        st.success("FFmpeg Available")
    else:
        st.warning("FFmpeg Not Detected")

    st.divider()

    st.subheader("Features")

    st.write("✓ Video downloading")
    st.write("✓ Audio downloading")
    st.write("✓ Quality selection")
    st.write("✓ Download progress")
    st.write("✓ File management")

    st.divider()

    st.caption("Powered by Python, Streamlit and yt-dlp")


# ==================================================
# DOWNLOAD INTERFACE
# ==================================================

st.subheader("Download Media")

url = st.text_input(
    "YouTube Video URL",
    placeholder="Paste your YouTube link here...",
    value=st.session_state.video_url
)

authorized = st.checkbox(
    "I own this content or have permission to download it."
)


if st.button("🔍 Inspect Video", use_container_width=True):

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

            st.session_state.video_info = info
            st.session_state.video_url = url

            st.success("Video information loaded successfully!")

        except Exception as error:

            st.session_state.video_info = None

            st.error("Unable to inspect this video.")

            st.caption(str(error))


# ==================================================
# VIDEO INFORMATION
# ==================================================

if st.session_state.video_info:

    info = st.session_state.video_info

    st.divider()

    st.subheader("📺 Video Information")

    col1, col2 = st.columns([1, 2])

    with col1:

        thumbnail = info.get("thumbnail")

        if thumbnail:

            try:
                st.image(
                    thumbnail,
                    use_container_width=True
                )
            except Exception:
                st.info("Thumbnail unavailable.")

    with col2:

        st.markdown(f"**{info.get('title', 'Unknown Title')}**")

        st.write(
            f"**Channel:** {info.get('channel', 'Unknown')}"
        )

        st.write(
            f"**Duration:** {duration_text(info.get('duration'))}"
        )

        views = info.get("view_count")

        st.write(
            f"**Views:** {views if views is not None else 'Unknown'}"
        )

    # ==================================================
    # AVAILABLE QUALITIES
    # ==================================================

    st.divider()

    st.subheader("Available Qualities")

    resolutions = get_resolutions(info)

    if resolutions:

        st.write(
            " | ".join(f"{height}p" for height in resolutions)
        )

    else:

        st.info("No resolution information available.")

    # ==================================================
    # DOWNLOAD SETTINGS
    # ==================================================

    st.divider()

    st.subheader("⚙️ Download Settings")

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

            st.warning(
                "FFmpeg is not installed. "
                "Audio will be downloaded in its available format "
                "instead of being converted to MP3."
            )

    # ==================================================
    # DOWNLOAD ACTION
    # ==================================================

    if st.button(
        "⬇️ Download Now",
        use_container_width=True
    ):

        if not authorized:

            st.warning(
                "Please confirm that you have permission "
                "to download this content."
            )

        else:

            progress = st.progress(0)
            status = st.empty()

            try:

                download_media(
                    st.session_state.video_url,
                    media_type,
                    selected_resolution,
                    progress,
                    status
                )

                progress.progress(1.0)

                status.success(
                    "Download completed successfully!"
                )

                st.balloons()

            except Exception as error:

                status.error("Download failed.")

                st.error(str(error))


# ==================================================
# DOWNLOADED FILES
# ==================================================

st.divider()

st.subheader("📁 Downloaded Files")

files = sorted(
    [
        file for file in DOWNLOAD_DIR.iterdir()
        if file.is_file() and file.name != ".gitkeep"
    ],
    key=lambda file: file.stat().st_mtime,
    reverse=True
)

if files:

    for index, file in enumerate(files):

        col1, col2 = st.columns([3, 1])

        with col1:

            st.write(f"📄 {file.name}")

            size = file.stat().st_size / (1024 * 1024)

            st.caption(f"File size: {size:.2f} MB")

        with col2:

            with open(file, "rb") as downloaded_file:

                file_data = downloaded_file.read()

            st.download_button(
                label="⬇ Download",
                data=file_data,
                file_name=file.name,
                key=f"download_file_{index}_{file.name}",
                use_container_width=True
            )

else:

    st.info("No downloaded files yet.")


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.caption(
    "YouTube Media Downloader | Built with Python and Streamlit"
)

st.caption(
    "Download responsibly. Respect copyright and "
    "YouTube's Terms of Service."
)

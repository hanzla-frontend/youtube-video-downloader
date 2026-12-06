
# 🎬 YouTube Media Downloader

A Streamlit-based YouTube Media Downloader that allows users to inspect video information, select video quality, and download video or audio files using Python and yt-dlp.

## 🚀 Features

- 🎥 Download YouTube videos
- 🎵 Download audio
- 📺 Select video quality and resolution
- 🔍 Inspect video information before downloading
- 🖼️ Display video thumbnails
- ⏱️ Show video duration and view count
- 📊 Real-time download progress
- 📁 Manage downloaded files
- ⚡ FFmpeg support for MP4 merging and MP3 conversion
- 🎨 Modern dark-themed user interface

## 🛠️ Technologies Used

- Python
- Streamlit
- yt-dlp
- FFmpeg
- pathlib
- shutil

## 📋 Requirements

- Python 3.10 or higher
- FFmpeg (optional, recommended for audio conversion and video merging)
- Internet connection

## 📦 Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Open the project folder

```bash
cd youtube-media-downloader
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

**Windows:**

```bash
.venv\Scripts\activate
```

**Linux / macOS:**

```bash
source .venv/bin/activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
streamlit run app.py
cd C:\Users\sky\Desktop\youtube_ai_manager
.\.venv\Scripts\python.exe -m streamlit run app.py
```

The application will open in your browser, usually at:

```text
http://localhost:8501
```

## 📂 Project Structure

```text
youtube-media-downloader/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
└── downloads/
    └── .gitkeep
```

## ⚙️ FFmpeg Installation

FFmpeg is recommended for:

- Combining separate video and audio streams.
- Converting downloaded audio into MP3.
- Supporting additional media processing.

Download FFmpeg:

https://ffmpeg.org/download.html

Make sure FFmpeg is added to your system PATH.

## 📸 Application Workflow

1. Open the application.
2. Paste a YouTube video URL.
3. Confirm that you own the content or have permission to download it.
4. Click **Inspect Video**.
5. Review video information and available resolutions.
6. Select Video or Audio.
7. Choose your preferred quality.
8. Click **Download Now**.
9. Download the resulting file.

## ⚠️ Disclaimer

This project is intended for personal and educational use.

Only download content that you own or are authorized to download. Respect copyright laws, YouTube's Terms of Service, and content creators' rights.

## 👨‍💻 Author

Developed as a Python project to explore:

- Python development
- Streamlit application development
- Media processing
- Third-party Python libraries
- User interface design

## 📄 License

This project is available under the MIT License.

import os
import subprocess
import tempfile
from pathlib import Path

import streamlit as st
from openai import OpenAI

MAX_UPLOAD_BYTES = 200 * 1024 * 1024
MAX_AUDIO_BYTES = 24 * 1024 * 1024
SUPPORTED_VIDEO_TYPES = ["mp4", "mov", "m4v", "webm", "avi", "mkv"]

st.set_page_config(page_title="AI Video to Text", page_icon="🎬", layout="centered")
st.title("🎬 AI Video to Text")
st.write("Turn a video's speech into a downloadable text transcript.")
st.caption(
    "Video and extracted audio are handled in temporary storage. The audio is sent to OpenAI for transcription. "
    "Do not upload sensitive content unless you have reviewed the provider's data policies."
)

api_key = os.getenv("OPENAI_API_KEY", "").strip()
if not api_key:
    st.error("OPENAI_API_KEY is not set. Add it to your environment before starting the app.")
    st.stop()

video = st.file_uploader(
    "Choose a video",
    type=SUPPORTED_VIDEO_TYPES,
    help="MP4, MOV, M4V, WebM, AVI, or MKV; maximum upload size is 200 MB.",
)

if video is not None:
    if video.size > MAX_UPLOAD_BYTES:
        st.error("This video exceeds the 200 MB upload limit.")
        st.stop()

    st.video(video)
    if st.button("Transcribe video", type="primary", use_container_width=True):
        try:
            with st.spinner("Extracting speech audio and creating your transcript…"):
                suffix = Path(video.name).suffix.lower() or ".mp4"
                with tempfile.TemporaryDirectory() as work_dir:
                    work = Path(work_dir)
                    input_path = work / f"video{suffix}"
                    audio_path = work / "audio.mp3"
                    input_path.write_bytes(video.getvalue())

                    try:
                        result = subprocess.run(
                            [
                                "ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error",
                                "-i", str(input_path), "-vn", "-ac", "1", "-ar", "16000",
                                "-b:a", "64k", "-y", str(audio_path),
                            ],
                            capture_output=True,
                            text=True,
                            timeout=300,
                            check=False,
                        )
                    except FileNotFoundError as exc:
                        raise RuntimeError("FFmpeg is missing. Install it and make sure it is on PATH.") from exc
                    except subprocess.TimeoutExpired as exc:
                        raise RuntimeError("Audio extraction timed out; try a shorter video.") from exc

                    if result.returncode != 0 or not audio_path.exists():
                        raise RuntimeError("Could not extract audio. Check that the video is valid and has an audio track.")
                    if audio_path.stat().st_size == 0:
                        raise RuntimeError("No audio was found in the video.")
                    if audio_path.stat().st_size > MAX_AUDIO_BYTES:
                        raise RuntimeError("Extracted audio exceeds 24 MB. Try a shorter or compressed video.")

                    client = OpenAI(api_key=api_key)
                    with audio_path.open("rb") as audio_file:
                        response = client.audio.transcriptions.create(
                            model="gpt-4o-mini-transcribe",
                            file=audio_file,
                        )
                    transcript = response.text.strip()

            if transcript:
                st.success("Transcript is ready.")
                st.text_area("Transcript", value=transcript, height=320)
                st.download_button(
                    "Download transcript (.txt)",
                    data=transcript.encode("utf-8"),
                    file_name=f"{Path(video.name).stem}-transcript.txt",
                    mime="text/plain",
                    use_container_width=True,
                )
            else:
                st.warning("The transcription service returned an empty transcript.")
        except Exception as exc:
            st.error(f"Transcription failed: {exc}")

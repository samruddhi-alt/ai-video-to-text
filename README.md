# AI Video to Text

A Streamlit app that extracts audio from a video with FFmpeg and creates a transcript using the OpenAI Audio API. View the transcript and download it as a `.txt` file.

## Features

- Upload MP4, MOV, M4V, WebM, AVI, or MKV videos (up to 200 MB).
- Extract mono MP3 audio using FFmpeg.
- Transcribe speech with OpenAI's `gpt-4o-mini-transcribe` model.
- View and download the resulting transcript.
- Read the API key from the server-side `OPENAI_API_KEY` environment variable; no real secret is stored in this repository.

## Requirements

- Python 3.10+
- FFmpeg installed and available on `PATH`
- An OpenAI API key with access to the transcription API

## Run locally

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
```

Copy `.env.example` to `.env`, replace the placeholder with your API key, then export it before launching Streamlit. Streamlit does not load `.env` automatically:

```bash
# macOS/Linux
set -a && source .env && set +a
streamlit run app.py
```

```powershell
# Windows PowerShell (set the key for this terminal session)
$env:OPENAI_API_KEY = "your-api-key"
streamlit run app.py
```

Never commit `.env` or paste a real API key into source code, issues, or logs. For deployment, configure `OPENAI_API_KEY` using your hosting platform's server-side secrets/environment settings.

## Limits and privacy

The app accepts videos up to 200 MB and limits extracted audio to 24 MB to stay within common transcription upload limits. Longer or higher-quality audio may require a shorter or compressed video. FFmpeg must be installed separately from Python packages.

Uploaded data is processed in a temporary directory that is removed after the request completes. Extracted audio is sent to OpenAI for transcription. Review the current provider data-use and retention policies before processing sensitive content. This starter app does not include authentication, rate limiting, or usage quotas; add these before exposing a deployment to the public internet.

## Troubleshooting

- **OPENAI_API_KEY is not set:** Configure it in your shell or hosting environment, then restart the app.
- **FFmpeg is missing:** Install FFmpeg and make sure its executable is on `PATH`.
- **Audio extraction failed:** Ensure the video is valid and includes an audio track.
- **Audio exceeds 24 MB:** Try a shorter or compressed video.

## License

No license has been selected. Add a license if you want to grant permission for others to reuse or distribute this project.

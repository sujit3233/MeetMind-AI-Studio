# MeetMind AI

**An Intelligent Multilingual Meeting and Learning Assistant**

Developed by Sujit Moharkar and Shruti Yewale as an engineering project.

[Live application](https://meetmind-ai-studio.pages.dev/) · [Testing and verification](TEST_REPORT.md)

## Overview

MeetMind AI helps students and meeting participants record conversations, review transcripts and prepare notes for later reference. It supports English, Hindi and Marathi for transcription and AI-generated content, with browser-local session storage and optional cloud AI processing.

## Features

- Microphone, supported browser-tab audio and mixed-source recording; pause, resume, bookmarks and WAV export.
- Timestamped, editable transcripts, saved-audio transcription and a separate correction draft.
- Meeting summaries, study notes, action items, questions and quizzes based on the transcript.
- Local profiles, searchable session library, text export and backup.
- Optional automatic transcription and meeting notes, enabled with explicit cloud-processing consent.
- Google Meet and Zoom web capture presets; manual YouTube caption import.

## Technology stack

| Component | Technology |
| --- | --- |
| Frontend | HTML, CSS, JavaScript |
| Audio capture | Web Audio API, AudioWorklet, 16 kHz mono PCM / WAV |
| Local storage | IndexedDB and localStorage |
| Speech recognition | Cloudflare Workers AI — Whisper Large V3 Turbo |
| Text generation | Cloudflare Workers AI — Gemma 4 |
| Backend | Cloudflare Pages Functions |
| Usage logging | Cloudflare D1 |

## System architecture

```text
Microphone / supported browser tab / imported media
                    |
            Web Audio processing
                    |
              WAV audio chunks
                    |
           IndexedDB (local storage)
                    |
           Optional cloud processing
                    |
      Pages Functions (/api/ai) + D1 usage log
                    |
            Workers AI (Whisper / Gemma)
                    |
      Transcript / notes / questions / quiz
```

Audio is processed in chunks of up to 30 seconds. With consent, the backend sends audio to Whisper for transcription and transcript text to Gemma for analysis. The resulting text can be reviewed, edited and exported. D1 logs usage estimates, not audio or transcripts. The recording language and AI output language can be selected independently.

## Running locally

Requires Node.js 22 or later.

```bash
npm ci
npm test
npm run build
npm run dev
```

Local preview supports local recording and storage. For mock AI responses during development, use `MOCK_AI=1 npm run dev`. Mock responses are not evidence of real model performance.

## Cloudflare deployment

1. Connect this repository to a Cloudflare Pages project.
2. Set production branch to `main`, build command to `npm run build`, and output directory to `dist`.
3. Create a D1 database and execute the statements in `schema.sql`.
4. Configure production bindings: Workers AI as `AI`, D1 as `DB`.
5. Set `ENABLE_CLOUD=true` and configure a private `QUOTA_SALT` secret (at least 32 random characters). Never commit secrets.
6. Redeploy and test the live application with a non-sensitive audio sample.

The application is hosted independently of the developer's computer. Provider quotas and availability apply. A successful `GET /api/ai` configuration check does not establish that live model inference is working.

## Demonstration workflow

1. Create a local profile and open Recording Studio.
2. Select microphone or a supported meeting tab, and obtain participants' permission.
3. Choose recording and output languages. Enable optional cloud AI if desired.
4. Record a short sample, pause/resume, and stop. Play the saved audio.
5. Review the transcript, generate notes, ask a question and generate a study quiz.
6. Open the Library to review and export the saved session.

For Google Meet or Zoom web, use desktop Chrome or Edge and select the meeting tab with **Share tab audio** in the browser picker. MeetMind does not join meetings or authenticate with the providers.

## Privacy and limitations

- Local profiles provide an interface lock, not server authentication, encrypted storage or cross-device sync. Export important sessions before clearing browser data.
- Recording requires participant permission; cloud processing is optional and requires consent.
- Microphone and tab capture depend on browser permissions and capabilities. The application does not automatically record native Zoom meetings or extract captions directly from YouTube URLs.
- Recording is capped at 60 minutes; media import is limited to 25 MB / 60 minutes. Abrupt termination may lose the last unsaved chunk.
- AI output and mixed-language transcription may contain errors. Speaker diarization and independently verified citation accuracy are not provided.
- Shared provider quotas, network and inference failures can affect AI features. The public endpoint is not authenticated for broad production use.

## Testing

See [TEST_REPORT.md](TEST_REPORT.md) for historical automated checks, known verification gaps and the manual acceptance checklist. Current deployed-browser behavior, real model accuracy and performance should be measured before making claims.

## Community and licensing

The source is publicly visible; an open-source license is pending approval by the relevant rights holders. Feedback and issue reports are welcome. See [contributor guidance](CONTRIBUTING.md), [community guidelines](CODE_OF_CONDUCT.md), [security reporting](SECURITY.md) and the [open-source readiness roadmap](docs/OPEN_SOURCE_ROADMAP.md).

## Developers

- Sujit Moharkar
- Shruti Yewale

## References

- [Cloudflare Pages Git integration](https://developers.cloudflare.com/pages/get-started/git-integration/)
- [Pages Functions bindings](https://developers.cloudflare.com/pages/functions/bindings/)
- [Workers AI models](https://developers.cloudflare.com/workers-ai/models/)
- [Workers AI pricing](https://developers.cloudflare.com/workers-ai/platform/pricing/)

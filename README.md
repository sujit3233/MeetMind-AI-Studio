# MeetMind AI — Liquid Studio v2

**Developed by Sujit Moharkar and Shruti Yewale.**

Fresh, dependency-free website and Cloudflare Pages Functions backend. Reference-inspired midnight navy and violet Liquid Glass design, responsive dashboard, animated orb, subtle glass reflections, profile entry and custom SVG graphics. No external assets or API secrets in the frontend.

## Deploy without using your Mac terminal

1. Extract this ZIP. Use your existing **MeetMind-AI-Studio** GitHub repository, or create a separate repository if you prefer to keep the old site untouched. Before updating, export old sessions from the previous site. Upload over the existing root files; do not delete your Cloudflare project. Upload the files/folders at the top level: `public/`, `functions/`, `tests/`, `package.json`, `package-lock.json`, `build.js`, `schema.sql`, `README.md`, `TEST_REPORT.md`. Do not upload only the ZIP or only `public/`.
2. In Cloudflare, go to **Workers & Pages → Create application → Pages → Import an existing Git repository**. Connect GitHub and select the repository. If you are on the Workers-only flow, choose Pages instead.
3. Set build configuration: production branch `main`; framework preset `None`; build command `npm run build`; build output directory `dist`; root directory blank (repository root). Save and deploy. The UI should load on the assigned `*.pages.dev` URL. The AI status will say not configured initially. This is intentional.
4. In Cloudflare dashboard, open **D1 SQL Database** and create a database (e.g. `meetmind-usage`). Open the database console and run both statements from `schema.sql` (one at a time if necessary).
5. Return to the Pages project → **Settings → Bindings → Add**. Add a Workers AI binding named `AI` and D1 database binding named `DB` (choose your database). Configure for Production. For preview deployments, add separate preview bindings if desired.
6. In project Settings → Variables and Secrets, add a plaintext variable `ENABLE_CLOUD` with value `true` and an encrypted secret `QUOTA_SALT` with a long random value (at least 32 characters). Never commit the secret to GitHub or paste it into chat. Redeploy the latest production deployment after setting these bindings/variables.
7. Open the deployed site → Studio. The AI status should report connected (this checks bindings, not model availability). Record a short, non-sensitive sample with consent. Stop, transcribe, generate notes and ask a question. Verify content and monitor usage in the Workers AI dashboard. `GET /api/ai` returns configuration status only.

Keep Workers and D1 on their Free plans. Do not upgrade to Paid. The site is hosted independently of your computer. The provider enforces its shared account quota. MeetMind no longer imposes custom project or per-client daily caps; D1 usage entries are estimates, not an exact billing meter. No payment or unlimited usage is promised. A public endpoint can be abused; for wider public release add verified authentication/Turnstile and monitoring. The initial build is intended for a limited class demonstration.

## What is included

- Home, Studio, Library, About; Google Meet and Zoom buttons with capture presets and recognizable local SVG marks; microphone, supported tab audio or mixed capture, pause/resume, bookmarks and timer; 30-second audio chunks saved in IndexedDB; playback and WAV export; audio/video import up to 25 MB/60 minutes; 60 minute recording cap.
- Optional chunk-by-chunk cloud transcription during recording or after recording; timestamped editable transcript, AI notes (meeting, study guide, action items, beginner explanation), Ask MeetMind, manual notes, text export. Paste YouTube captions or import a caption file. Direct YouTube URL extraction is not included.
- Local profiles with a name, a 4–8 digit passcode, personalized greeting and profile-filtered session library. This is a device-local interface lock, not server-side authentication, not encrypted storage, and not cross-device sync. Profiles use salted PBKDF2 hashes, but local data can still be accessed through browser developer tools. Previous recordings are not automatically assigned to new profiles; export them before upgrading. Last unsaved recording chunk can be lost on abrupt termination (up to roughly 30 seconds plus pending storage). Do not clear browser data before exporting.
- Cloud AI: `@cf/openai/whisper-large-v3-turbo` and `@cf/google/gemma-4-26b-a4b-it`. D1 stores usage records only (daily HMAC of client IP, budget cost, random ID), not audio/transcripts. Delete old usage records periodically in the D1 console if desired: `DELETE FROM usage_events WHERE day < date('now','-30 days');`.
- Server-side AI binding, content size/type checks, same-origin request check, D1 usage logging, fail-closed on logging errors, no browser credentials. Usage logging is not authentication. No semantic citation verification, speaker diarization or guaranteed transcription accuracy. Users must review output and obtain participant permission before recording or uploading.

## Architecture

Browser Web Audio → 16kHz mono PCM → 30s WAV chunks → IndexedDB (local) → optional same-origin `/api/ai` → D1 usage log → Workers AI Whisper / Gemma → editable transcript / notes / Q&A. Long transcripts over 30 KB must be split manually. Live transcription is chunked, not instantaneous streaming captions. Microphone capture needs HTTPS. Tab audio is desktop-browser dependent; choose a tab and enable share audio. For mobile use mic/import. No independent offline transcription model is bundled.

## Local development (optional)

Node 22+. `npm ci`, `npm test`, `npm run build`, `npm run dev` (preview serves local mode only). `MOCK_AI=1 npm run dev` enables **mock responses only** for local testing. Never use mock output as real AI evidence. Browser smoke test: install Python Playwright and Chromium, then run `python tests/browser-smoke.py` (adjust Chromium path if needed). See TEST_REPORT.md.

Official documentation: https://developers.cloudflare.com/pages/get-started/git-integration/ ; https://developers.cloudflare.com/pages/functions/bindings/ ; https://developers.cloudflare.com/workers-ai/models/ ; https://developers.cloudflare.com/workers-ai/platform/pricing/ .

## Google Meet and Zoom recording

Open the meeting in desktop Chrome or Edge, then open MeetMind in another tab. Select Google Meet or Zoom under Connect & Capture, or in Session setup. Confirm that all participants have given permission. Choose whether to enable cloud AI and live transcription, then click Start recording. In the browser picker, select the meeting tab and enable Share tab audio. The preset captures the tab and microphone together; you can change to tab-only if preferred. This does not join a meeting, authenticate with Google/Zoom, or record the native Zoom desktop client automatically. Use mic-only or file import when tab audio is unavailable.

## Updating the deployed project

If the existing Pages project is linked to MeetMind-AI-Studio, committing the updated files to main triggers a new deployment when automatic deployments are enabled. Keep build command `npm run build`, output `dist`, root blank. Existing production AI and D1 bindings remain attached to the Pages project. If they were never configured, follow steps 4–7 above. Do not publish API tokens or secrets.

## Multilingual support (2.1)

In Studio, choose Recording language (Auto, English, Hindi, Marathi) and AI notes & answers language (English, Hindi, Marathi). Auto lets Whisper detect language per chunk; mixed-language accuracy may vary. Explicit language applies to subsequent transcription chunks. Previously processed chunks are not automatically retranscribed. Output language controls Gemma notes and Q&A independently. Preferences are saved with each session; the UI itself remains English. Review model output for accuracy.

## Transcription quality update

Recording language and optional context terms guide Whisper; moderate DC removal and gain are applied only to the inference copy. Retry transcription reprocesses saved audio into a separate review draft; AI correction drafts use Gemma and cannot recover misheard speech. Review against audio and manually copy verified text to the transcript. Both actions consume quota. Raw audio and original transcript remain unchanged until the user edits them. Accuracy improvement must be measured with real samples.

## Study workspace update (2.3)

About includes both co-developers. Capture buttons open Google Meet or Zoom in a new tab and prepare the capture source; YouTube opens the official site and the transcript workspace for manually imported captions. Recording no longer requires a separate permission checkbox; obtain participant permission before starting or importing. Browser microphone and tab-sharing prompts still apply. Cloud AI processing remains opt-in. Smart notes have expanded templates and source-grounded instructions. Study quiz generates up to five four-option questions from the transcript in the selected output language; scoring and explanations are local, and quiz state is saved per session. Review generated answers; model output is not independently fact-checked. AI generation uses the existing free quota; opening provider sites does not automatically join or record meetings.

## Focused workspace update

Separate hash routes for Studio, Live Transcript, Smart Notes, Ask, Quiz, My Notes, Bookmarks and AI Insights. Shared session controls preserve the current local session; use the session picker to switch saved sessions. AI Insights displays local session readiness and generates an optional source-grounded brief using the existing Ask endpoint. No new AI calls occur automatically. Existing Cloudflare settings and browser storage are unchanged.

## Productivity update (3.0)

Adds Action Items, Flashcards, Concept Map, Translation, Activity and Settings workspaces. AI outputs are generated on demand using the existing Ask endpoint and selected language, and must be reviewed. Chat history is local and the previous turn supplies limited context. Word/TXT export and browser Print/Save as PDF are available in Settings. Text backups restore as new copies; audio must be exported separately and quiz/task state is not restored. The PWA caches static shell files only, never AI requests; installation depends on browser. Local profiles are not real cloud authentication. Speaker diarization and cloud login remain future work. No new paid service or quota limit is introduced.

Follow-up: appearance now resolves the system theme, local profile photos and session notifications are available, and productivity tools use a dedicated validated API operation. Backups contain text only. The concept map is a visual overview, not automatic speaker identification. Browser and live-model verification are still required.

Interrupted recording recovery: when the browser restores the same tab/session, MeetMind can reopen previously saved audio chunks without reactivating the microphone. The last unsaved chunk may be lost. Activity includes local AI request and error counts, not provider Neurons. Text backup excludes audio and study state.

## Focused workspace simplification

Ten sidebar destinations: Home, Recording Studio, Live Transcript, Smart Notes, Ask MeetMind, Study Quiz, AI Insights, Library, Settings, About & Privacy. Translation and bookmarks are collapsible tools in Live Transcript; action items and personal notes live in Smart Notes; activity lives in AI Insights. Word, TXT and browser Print/Save as PDF actions appear on the relevant workspace. Settings keeps theme, compact navigation and text backup/restore. Notification center, profile photo UI, command palette, flashcards, mind map and PWA installation UI are retired; browser-local historical session records are not deleted. Existing links to merged routes resolve to their parent; old flashcards and map links route to Quiz and Notes. The previous service worker and its named static shell caches are retired, not IndexedDB or profile storage. Actual AI features and Cloudflare configuration are unchanged. Browser and live-model checks remain required.

## Meeting demonstration reliability update

Desktop Chrome/Edge are recommended for browser-tab audio. Start opens the browser's own sharing prompt directly; choose the meeting tab, enable tab audio, then allow the microphone for mixed capture. Source meters indicate signal activity only, not speaker identity or verified recording content. Audio and cloud completion are reported separately; a failed live request pauses the live queue and unprocessed chunks can be resumed in Live Transcript. Pause and resume require worklet acknowledgements; source termination stops capture. Cloud calls have bounded client wait times (60 s ASR / 90 s text); cancellation cannot guarantee the provider stops computation. Optional Auto minutes requires explicit cloud consent; it processes remaining chunks and generates meeting notes on Stop only when live processing has not failed. Long Meeting notes and Executive summary use up to 12 sections of 18 KB, then synthesis bounded by 30 KB; this can consume more free quota and may lose information. Other AI operations keep their limits. The existing 30 s maximum chunk size, browser storage schema and provider free plan are unchanged. Browser permissions cannot be bypassed; actual Meet/Zoom two-person capture and production model quality must be tested on the target device.

Recording hotfix: Start stays usable after saved audio; selecting New recording preserves the previous session, creates a fresh session, and requires a second explicit Start click for browser permission. Missing cloud consent or unavailable configuration disables optional cloud processing for that capture rather than blocking local recording. Stage-specific permission and audio-engine errors appear in the studio; optional AI is never enabled automatically. Entry HTML and root JS request revalidation to reduce stale deployments. Actual browser permissions still require user action.

Simplified studio: one explicit AI consent enables live transcription and automatic meeting notes (both can be switched off before recording). Manual AI requests prompt for consent if needed. Live preview and all main tools are accessible below recording controls. Notes, quiz, Ask, Insights and productivity tools transcribe saved audio first if the transcript is empty; partial transcripts remain reviewable. Configuration check validates D1 table access without model inference, and provider errors distinguish quota, busy, unavailable model and timeout. A successful configuration check does not establish provider availability. No paid services, storage migration or quota bypass added. Actual deployed endpoint and inference remain to be verified.

Gemma text-output hotfix: all text generation explicitly disables thinking with `chat_template_kwargs: { enable_thinking: false }`, matching the Workers AI official Gemma summarization example. Only nonempty final answer text is accepted, never reasoning or tool arguments. Empty or length-limited output is reported separately. Existing model, quota, consent, UI and stored data are unchanged. Production model behavior still requires verification.

Clean notes view: explicit source segment tags are hidden by default in Smart Notes, Study Quiz and AI Insights (including their text exports). Smart Notes offers Show source references / edit original notes. Original AI output and transcript timestamps are retained in local storage; the view toggle makes no AI requests. The original source-rich notes remain editable and exportable.

Automatic AI preference is now saved per local profile in browser storage after explicit opt-in. One control enables live transcription and automatic meeting notes; the previous two checkboxes are internal. New or reopened sessions use the saved preference, including after reload. Opt-out is remembered and automatic cloud processing stops; first-time users can choose local-only. Browser microphone/tab sharing permission remains required. Notes are generated on Stop when audio and cloud service are available; quota, network and inference failures still require manual retry. No automatic quiz or extra paid calls.

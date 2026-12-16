# Contributing to MeetMind AI

Thank you for your interest in making multilingual meeting and learning tools more accessible.

## Before starting

This repository is publicly visible, but the maintainers have not yet confirmed an open-source license. Public visibility does not grant permission to redistribute or modify the code. Until an appropriate license is approved by all relevant rights holders, please limit participation to feedback, bug reports and discussion; do not submit code patches without explicit permission. The workflow below describes the proposed process once licensing is resolved.

## Development workflow (after licensing approval)

1. Discuss the proposed change in a GitHub issue first.
2. Fork the repository, clone your fork and create a focused branch.
3. Install Node.js 22 or later and run:

```bash
npm ci
npm test
npm run build
npm run dev
```

Use `MOCK_AI=1 npm run dev` for mock responses when needed. Mock responses do not validate live inference.

4. Add or update tests for behavior changes. Reproduce browser issues with a short, synthetic audio sample and note the browser version.
5. Open one focused pull request, link the issue, explain the change and include actual test results. Disclose generated code and verify it yourself.
6. Address maintainer feedback; merging is subject to review.

See [README.md](README.md) and [TEST_REPORT.md](TEST_REPORT.md) for architecture and known limitations.

## Useful contributions

- Accessibility feedback for keyboard navigation and screen readers.
- Reproducible multilingual transcription or interface issues using consented, non-sensitive samples.
- Browser compatibility findings and clear setup-documentation corrections.
- Regression tests and improvements proposed for discussion.

Never upload private recordings, transcripts, credentials, or personal information. Do not create trivial changes solely to inflate contribution metrics. Be respectful and follow the [community guidelines](CODE_OF_CONDUCT.md).

# Security and Privacy

## Credential handling

- Never commit `.env` or real API keys, licenses, tokens, or credentials.
- Use `.env.example` for variable names and non-secret defaults only.
- Keep Rasa and Qwen credentials out of `voice/demo_ui.html` and all other browser assets.
- Rotate any credential that was accidentally shared or committed; deleting it from a later commit is not sufficient.

## Passenger and audio data

This repository contains fictional hackathon fixtures. Do not add real passenger records, baggage tags, identity documents, medical details, or voice recordings without authorization.

The demo stores no passenger audio by design. Generated assistant WAV samples contain scripted support responses. Review any new samples before publishing them.

## Local service exposure

The demo is intended for local use on `127.0.0.1`. Do not expose the Rasa, TTS, or demo servers directly to the public internet without adding appropriate authentication, authorization, TLS, rate limiting, and operational controls.

## Reporting a vulnerability

Do not include credentials or private passenger data in a public issue. Use GitHub's private vulnerability-reporting mechanism when available, or contact the repository maintainer privately with reproduction details and affected files.

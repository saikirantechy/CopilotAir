# Third-Party Notices

CopilotAir integrates third-party software and hosted services. Their licenses and terms remain applicable.

## Rasa

- Project: https://rasa.com/
- This project pins a Rasa Pro Mantle development release and requires a compatible Rasa license.
- Rasa licensing is separate from this repository and from Qwen3-TTS.

## Qwen3-TTS

- Source: https://github.com/QwenLM/Qwen3-TTS
- License file: https://github.com/QwenLM/Qwen3-TTS/blob/main/LICENSE
- The Qwen3-TTS source repository is distributed under Apache License 2.0.
- Default model used by the verified local demo: https://huggingface.co/Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice

Review the applicable model card and checkpoint terms before redistributing model weights or generated voices. Software licensing does not grant rights to clone or publish another person's voice. Use voice-cloning features only with recordings you own or are authorized to use.

## Google Gemini

- The conversation model is configured through Rasa's Gemini provider and uses a user-supplied Google AI Studio API key.
- Google API terms, quotas, pricing, and data-handling terms apply separately.

## Browser Web Speech API

Speech recognition support varies by browser and operating system. Browser speech recognition may use browser-vendor services and is not represented here as a self-hosted open-source STT engine. A text-input fallback is included.

## PyTorch, Transformers, and audio libraries

PyTorch, Hugging Face Transformers, soundfile, and other installed dependencies retain their own licenses and notices. Review the package metadata in the isolated speech environment when redistributing those components.

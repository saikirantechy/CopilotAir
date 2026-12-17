"""Opt into Inspector speech without replacing Juniper's model or stock tool."""
from pathlib import Path
import argparse
import os
import yaml

ROOT = Path(__file__).resolve().parent
SAVED = ROOT / '.inspector-before-voice.yml'


def configure(action):
    path = ROOT / 'integrations.yml'
    raw = path.read_text()
    current = yaml.safe_load(raw)
    profile = yaml.safe_load((ROOT / 'voice.yml').read_text())
    inspector = current['channels']['inspector']
    if action == 'enable':
        if any(key in inspector and inspector[key] != value for key, value in profile.items()):
            raise SystemExit('Custom Inspector speech settings found; retain them and configure voice manually.')
        if not SAVED.exists():
            # Preserve only settings, not credentials; never overwrite an earlier snapshot.
            fd = os.open(SAVED, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, 'w') as f:
                yaml.safe_dump(inspector, f)
        inspector.update(profile)
        current['channels']['inspector'] = inspector
        path.write_text(yaml.safe_dump(current, sort_keys=False))
        print('Voice enabled: Azure Speech (free F0 tier) ASR + en-IN NeerjaNeural TTS.')
        print('Add AZURE_SPEECH_API_KEY (and AZURE_SPEECH_REGION if not eastus) to .env, then restart: uv run rasa inspect')
    else:
        if not SAVED.exists():
            raise SystemExit('No saved text settings; nothing changed.')
        if any(inspector.get(key) != value for key, value in profile.items()):
            raise SystemExit('Inspector settings changed since enable; retain them and restore text manually.')
        saved = yaml.safe_load(SAVED.read_text())
        for key in profile:
            inspector.pop(key, None)
            if key in saved:
                inspector[key] = saved[key]
        current['channels']['inspector'] = inspector
        path.write_text(yaml.safe_dump(current, sort_keys=False))
        SAVED.unlink()
        print('Text settings restored. Restart: uv run rasa inspect')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['enable', 'disable'])
    configure(parser.parse_args().action)

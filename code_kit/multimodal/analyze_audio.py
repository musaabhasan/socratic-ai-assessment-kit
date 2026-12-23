from __future__ import annotations

import os
from pathlib import Path


def transcribe_audio(path: str | Path, model: str | None = None) -> str:
    """Transcribe a recording with the OpenAI Audio API.

    The model has no default on purpose: speech models are retired regularly, and which one may receive student voices
    is the institution's decision. Set TRANSCRIBE_MODEL to the approved model.
    """
    audio_path = Path(path)
    if not audio_path.is_file():
        raise FileNotFoundError(audio_path)
    model = model or os.getenv("TRANSCRIBE_MODEL")
    if not model:
        raise RuntimeError("Set TRANSCRIBE_MODEL to an approved speech-to-text model")

    from openai import OpenAI

    with audio_path.open("rb") as audio_file:
        return OpenAI().audio.transcriptions.create(model=model, file=audio_file).text


if __name__ == "__main__":
    import sys

    print(transcribe_audio(sys.argv[1]))

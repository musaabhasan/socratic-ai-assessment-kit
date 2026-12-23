"""Slow work, done by a separate worker: turning a recording into a transcript the student can correct."""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

from celery import Celery

celery_app = Celery("agentic_assessor", broker=os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0"))
celery_app.conf.update(task_acks_late=True, task_time_limit=600)


def transcript_path(recording_id: str) -> Path:
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", recording_id):
        raise ValueError("Invalid recording id")
    return Path(os.getenv("TRANSCRIPT_DIR", "transcripts")) / f"{recording_id}.json"


@celery_app.task(name="transcribe_recording", autoretry_for=(ConnectionError, TimeoutError), retry_backoff=True, max_retries=3)
def transcribe_recording(recording_id: str) -> str:
    """Safe to run twice: if the transcript exists, nothing happens."""
    from multimodal.analyze_audio import transcribe_audio

    target = transcript_path(recording_id)
    if target.exists():
        return str(target)
    text = transcribe_audio(Path(os.getenv("RECORDING_DIR", "recordings")) / f"{recording_id}.webm")
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_suffix(".partial")
    partial.write_text(json.dumps({"text": text, "status": "waiting for the student to check"}), encoding="utf-8")
    partial.replace(target)  # readers never see half a file
    return str(target)

# Code kit

Companion code for *Architecting Socratic and Multimodal AI Evaluations*. It is small enough to read in an afternoon.
It is a teaching example, not a finished product: read "What is missing" before using it with students.

| Folder | What it holds | Chapter |
| --- | --- | --- |
| `socratic_engine/` | The hint ladder, the leak check, the route to a person, saved conversations | 9 |
| `api/` | The HTTP service, and the worker for recordings | 8, 9 |
| `tasks/` | Assignments, written by instructors as JSON | 3 |
| `evaluation/` | Prompt tests, rater agreement, sample size | 5, 10, 12 |
| `multimodal/`, `stylometry/` | Transcription, video frames, style measurements | 4 |
| `operations/` | Cost estimate | 14 |
| `moodle/` | Two plugins for Moodle 5.3 | 11 |

## Run it

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m unittest discover -s tests -t .
python -m tests.dana
```

None of that needs a model or a network connection. To start the service, copy `.env.example` to `.env`, fill it in, and run:

```powershell
uvicorn api.main:app --env-file .env
```

## What has been tested

- The Python tests cover the engine, the service, storage, and the tools.
- The Moodle provider's classes were run against the base classes from Moodle 5.3, with the web request replaced by a stand-in.
  Neither plugin has been installed in a running Moodle site. The local plugin's two functions were run with stand-ins
  for Moodle, which checks their logic and not how they fit into Moodle.

## What is missing

- A page in Moodle where students type and teachers read. The plugin offers the two web service functions such a page needs.
- Telling a person at once when a conversation is handed over. The service records it; someone must be alerted.
- Export and deletion of one student's data on request.
- PostgreSQL, backups, monitoring, and rate limits on the service itself.
- Your institution's approval.

## License

GNU General Public License, version 3 or later. It comes with no warranty.

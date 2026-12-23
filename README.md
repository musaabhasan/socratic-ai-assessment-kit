# Socratic AI Assessment Kit

Companion code and templates for the book *Architecting Socratic and Multimodal AI Evaluations* by Musaab Hasan.

The kit shows how software can respond to a student's answer with a question instead of a solution or a grade. **It is a
teaching example, not a finished product. Do not use it with real students as it is.** It has not been tested with a live
language model, and the Moodle plugins have not been installed in a running site.

| Item | What it holds | In the book |
| --- | --- | --- |
| [`code_kit/`](code_kit/README.md) | The engine, web service, evaluation tools, tests, and two Moodle plugins | Chapters 3 to 5, 8 to 12, and 14 |
| [`prompts.md`](prompts.md) | Prompts to adapt | Appendix A |
| [`templates.md`](templates.md) | Governance templates and notices to students | Chapters 7 and 13, Appendix C |
| [`CORRECTIONS.md`](CORRECTIONS.md) | Corrections to the book and the code | |

## Start here

You need Python 3.12 or later. None of this needs a model, an account, or real data.

```powershell
cd code_kit
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m unittest discover -s tests -t .
python -m tests.dana
```

## Data

There is no student or research data here. Every student, conversation, and score is invented.

## Before you use any of it

- Obtain your institution's approval and qualified advice on privacy, accessibility, and student support.
- The phrases and messages about distress are examples. They are not a clinical or emergency service, and nothing here alerts
  a person.
- Try the attack tests only on a system that you own or have written permission to test.
- Nothing here is legal advice, and none of the templates has been reviewed by a lawyer.

## How it was made

Musaab Hasan conceived and directed this project. AI tools supported it: under the author's direction, they were used to write
and test the code and to draft the prompts and templates.

## Questions and corrections

You may open an issue to report an error. Please do not include student data, passwords, or tokens. No support is promised.

## License

GNU General Public License, version 3 or later: see [`LICENSE`](LICENSE). It comes with no warranty. The book itself is not
included and is not covered by this license.

Product names belong to their owners and are used only to identify them. No affiliation or approval is implied.

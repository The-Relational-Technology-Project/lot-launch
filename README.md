# Library of Things Launch Plan (an experiment)

A guided workbook for housing developers in Shareable's Library of Things
Co-Lab. People write their own launch plan a section at a time, and the
workbook shows them what Shareable's [Library of Things Toolkit 2.0](https://www.shareable.net/toolkit/library-of-things/)
says about what they wrote, quoted word for word with links. Like
[Knowy](https://knowy.org), the Outer Sunset's neighborhood agent, it works
only from its notes and says when they do not cover something.

Made by the Relational Tech Project as a taste of what is possible for
Shareable, November 2026.

## How it works now

After feedback from Shareable (November 2026), the workbook stopped writing
anything on a person's behalf. Each section is three numbered steps,
and the welcome page tells people to expect at least an hour for the whole plan:

1. **Your plan, in your words.** Three or four questions, each with its own
   box. People start with first thoughts, and any box can be left blank.
2. **Things to consider.** A button brings three or four toolkit passages
   quoted word for word, with links, chosen for what they wrote. The server
   checks every quote against the toolkit and drops any that is not exact.
   Each opens with a short note, labelled as AI, on what the passage could
   mean for this team's building, city and plan (it also sees what they wrote
   in other sections); the note is not part of the plan. A passage goes
   into the plan only if the person ticks it. The person then goes
   back to the same boxes to refine what they wrote. There is no second set
   of boxes.
3. **Still to figure out.** A notepad only the person writes in. The tool can
   suggest questions the passages raise, and a tap adds one.

"Looks good, next" at the foot of the section moves on.

The plan page is meant to read like a plan, with a one-page overview first:

1. **Action guide.** Steps on a timeline, from now through the first months
   after opening. This is the one thing AI writes for the team: the
   function's `actions` action drafts it only from what they wrote (answers,
   open questions, kept passages), it is labelled as an AI draft, and every
   step can be edited, reordered or deleted. The page says when the answers
   have changed since it was drafted.
2. **Still to figure out.** Every open question from every section, as a
   checklist.
3. **Appendix.** What they wrote in each section, exactly as written, with
   the toolkit passages they kept. It starts on a new page in print and Word.

Every page carries an "experiment" label.

The plan can be saved as a PDF (through the browser's print dialog), downloaded
as a Word file, or copied with its headings, quotes and links for pasting into
Google Docs or Word. The Word file is built in the browser, so the plan is not
uploaded anywhere to make it.

## Starting from a document

The welcome page takes a PDF, a Word file (.docx) or a text file the team
already has, such as a grant application. The file is opened in the browser
(pdf.js for PDFs, loaded from cdnjs only when needed; Word files are unzipped
with the browser's own tools). Its text goes to the function's `sort` action,
which numbers the paragraphs and asks the model only which numbers answer
which question. The function then puts the team's own paragraphs, whole and
word for word, under those questions. The person sees what was found and
chooses whether to put it in; boxes they have already written in are left
alone.

Limits: whole paragraphs only, each under one question; about the first 40
pages (110,000 characters); scanned PDFs have no text to read; old .doc files
are not supported.

## Working as a team

The welcome page can hand out every question as a document: a Word download,
or a copy to paste into Google Docs. Anything already written in the
workbook comes along under its question. A team answers together, downloads
the document as a Word file (or PDF), and uploads it on the welcome page.

The page recognises that document by its questions, which it finds in order,
each at the start of a line. Each answer is the text between one question
and the next, so it goes back under its own question exactly. No AI is used
and nothing is sent anywhere. Because a team's document is the latest word,
it replaces what is in a box by default; the person can untick that. Any
other document goes through the AI sort described above.

## Changing the questions

`sections.json` is the one file that sets what the workbook asks: the project
fields, the sections, their order, and the questions in each (the `questions`
list: keep to three or four short ones). Edit it, push,
and run `./deploy.sh` so the server reads the same file.

## Pieces

- `index.html`: the workbook. No build step. Its look follows shareable.net
  and the toolkit cover (their colours, DM Sans and Source Serif 4); the cover
  image is loaded from Shareable's site, not copied here.
- `sections.json`: sections and questions (see above).
- `supabase/functions/lot-plan/`: the only thing that talks to a model. It owns
  the toolkit search and the instructions; the page sends answers, never a
  prompt. The workbook uses its `guide` action.
- `build-toolkit.py`: turns a saved copy of the toolkit web page into
  the function's `toolkit.json` (334 passages, each with its section, chapter,
  heading and a link back to that spot on Shareable's page).
- `deploy.sh`: deploys the function with the toolkit and `sections.json`.

## Earlier experiments, parked

Still in the repo and reachable by address, but no longer linked from the
workbook, because they have the model write in the person's voice:

- **The conversation** (`/chat`): one question at a time, with decisions the
  guide suggests locking in, a one-pager for residents, and a decision log.
- **The cohort wall** (`/wall`): teams post what they are stuck on.

## The toolkit text is not in this repo

The toolkit is Shareable's, under CC BY-NC-ND 4.0. `toolkit.json` is ignored by
git. It is uploaded with the function at deploy time and lives only inside it.
To rebuild it:

```bash
curl -sSL -A "Mozilla/5.0" -o /tmp/lot-page.html https://www.shareable.net/toolkit/library-of-things/
python3 build-toolkit.py /tmp/lot-page.html supabase/functions/lot-plan/toolkit.json
```

## Deploying

**The page (Vercel).** New project, import this repo, framework "Other", no build
command. Name it `lot-launch`. The function already accepts any `lot-launch*.vercel.app`
address; a custom domain goes in the `LOT_PLAN_ORIGINS` secret.

**The function (Supabase).** It runs on the Relational Tech Project's Supabase
project. With `SUPABASE_ACCESS_TOKEN` and `SUPABASE_PROJECT_REF` set:

```bash
./deploy.sh
```

If the function moves, change `API` at the top of the script in `index.html`.

## Limits worth knowing

- It runs on RTP's community Anthropic key (the `ANTHROPIC_COMMUNITY_KEY`
  secret on that Supabase project). The guards are an origin allowlist,
  input caps, 400 calls per address per hour (counted in memory) and 3,000
  calls a day (counted in the `lot_usage` table, so a restart does not reset
  it).
- Search is keyword search, not embeddings. Fine at 67,000 words.
- Citations point to sections of the web toolkit, not PDF page numbers.

## License

The code is under the license in `LICENSE`. The toolkit text is Shareable's and
is not covered by it.

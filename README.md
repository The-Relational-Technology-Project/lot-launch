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

After feedback from Shareable (November and December 2026), the workbook
stopped writing anything on a person's behalf, and its questions are
Shareable's own. The welcome page tells people to expect at least an hour.
Each section is:

1. **Your plan, in your words.** One box per question. Under each question
   is a pointer to the toolkit section and chapter that can help, linked.
   Any box can be left blank.
2. **Still to figure out.** A notepad only the person writes in. AI adds
   nothing here.
3. **"Looks good, next"** moves on.
4. **Optional: things to consider.** A closed panel under the button. Opened
   and asked for, it brings three or four toolkit passages quoted word for
   word, with links, chosen for what they wrote. The server checks every
   quote against the toolkit and drops any that is not exact. Each opens with
   a short note, labelled as AI, on what the passage could mean for this
   team's plan; the note is not part of the plan. A passage goes into the
   plan only if the person ticks it.

The workbook holds no files. Where a question is about a document (survey
results, floor plan, lending policy, budget, waiver), it asks where the team
keeps it, and the plan gathers those into "Documents that go with this plan".

## Counts, and sending a plan to Shareable

The function keeps three anonymous tallies in `lot_counts`: plans started,
plans with an action guide drafted, and plans sent to Shareable. Each browser
is counted once. To read them:

```bash
curl -s -X POST https://texakzqqenzpxawktbgx.supabase.co/functions/v1/lot-plan -H 'Origin: https://yourlibraryofthings.app' -H 'Content-Type: application/json' -d '{"action":"stats"}'
```

"Send a copy to Shareable" on the plan page emails the plan as plain text to
info@shareable.net, with a copy to the person, from
humans@relationaltechproject.org. Nothing is stored: no plan, no name, no
email address. It needs a Resend API key that may send from
relationaltechproject.org, saved on the Supabase project as the secret
`LOT_RESEND_API_KEY`. `"share": false` in `sections.json` hides the card.

## Changing the questions

`sections.json` is the one file that sets what the workbook asks: the project
fields, the sections, their order, the questions in each, the toolkit pointer
under each question (`help`, one per question) and which questions are about
a document (`docs`). Its `_readme` explains each part. Edit it, push, and run
`./deploy.sh` so the server reads the same file.

Bump `version` only when the questions change so much that saved answers
would land under the wrong ones. People who started before then begin fresh,
and the welcome page offers their earlier answers as a download or sorted
under the new questions.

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

"Ask the toolkit" also draws on the transcripts of Shareable's LoT Co-Lab
sessions, with Shareable's permission. They are recordings of people talking,
auto-captioned, so the workbook never quotes them: it shows a short AI
summary, labelled as one, with a link to the transcript. `sessions.json` is
ignored by git like the toolkit. To rebuild it from the same saved page
(needs `pdftotext`):

```bash
python3 build-sessions.py /tmp/lot-page.html supabase/functions/lot-plan/sessions.json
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

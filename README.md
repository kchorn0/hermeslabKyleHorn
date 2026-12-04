# hermeslabKyleHorn

INF601 - Advanced Programming in Python
Kyle Horn
Hermes Lab

## Hermes Agent: Plain-English Usage Reports

A persistent Hermes agent, running in my own container on the course server, that I drove over Telegram and SSH to turn raw meeting-usage CSV files into short, plain-English reports for non-technical readers. I taught it a reusable skill (`plain-usage-report`) and used it in three multi-step automation tasks.

## Description

At work I often get data-usage reports that are long and full of numbers, and I have to translate them for people who do not use computers much so they don't have to sift through the report. For this lab I made that my goal: give Hermes a usage report and have it produce a few plain sentences like *"About 7 out of 10 students showed up."*

Because the lab server has no web access and real work data should never go on a shared server, I used **fake** data: a "Class Zoom Meetings" report with made-up courses, made-up instructors, and dates from October and November 2026.

**How it works:**

1. I talk to Hermes in Telegram (my own bot). Hermes is the harness: it sends my message to the course's shared model, the model proposes tool calls (terminal, files, skills, memory), and Hermes runs them inside my container.
2. I use SSH into the same container to **check** what Hermes actually did, because Hermes often replied "done" or "saved" when the file was wrong, empty, or unchanged.
3. The skill tells Hermes to run a small Python script (`summarize.py`) for the numbers and to use **only** the script's output, then write the plain-English summary.

**How the assignment maps to this repo:**

| Assignment task | Where to find it |
|---|---|
| Task 1 – Bring the agent online | Bot connected and answering over my own Telegram bot. The first exchange ("hi" → "Hello! How can I assist you today?") opens `runs/00_setup_sample_data.txt`. |
| Task 2 – Three automation tasks | My automation tasks 1-3: `runs/06_task1_...`, `runs/07_task2_...`, `runs/08_task3_...` (see table below) |
| Task 3 – Reusable skill | `skill/plain-usage-report/`. Built in `runs/01`-`04`, used in a new conversation in `runs/05_skill_used.txt` |
| Task 4 – Write-up | This README |

> Note: the file names `06_task1`, `07_task2`, `08_task3` are my three **automation tasks**, which together make up the assignment's **Task 2**.

**The skill: `plain-usage-report`**

| Part | What it does |
|---|---|
| `SKILL.md` | YAML frontmatter (`name`, `description`) plus 4 steps: run the script, use only its facts, write 10 or fewer plain sentences ("about 7 out of 10 students", no tables or jargon, name the class/instructor/date for unusual meetings), save the summary next to the CSV. |
| `summarize.py` | Reads the CSV and prints totals, overall and per-course attendance, courses under 50%, meetings over 120 minutes, and meetings with 0 attendees (with course, instructor, and date). |

On the server the skill lives at `/opt/data/skills/data-science/plain-usage-report/`.

**The three automation tasks:**

| # | Task | Steps the agent took | What went wrong and how I fixed it | Result |
|---|---|---|---|---|
| 1 | **October report** – use the skill on a new month | Save the October CSV → run the skill → write the summary 2 sentences at a time | Saved the CSV with literal `\n` (fixed with `sed`). First summary said "100 hours" and named the wrong long meeting; my fix request made it *add* 5 more wrong lines. I saved that version as evidence, had it empty the file, then gave it the exact corrected sentences (taken from the script's output) to write 2 at a time. A duplicate command added a sentence twice, then a delete ran twice. | `runs/zoom_meetings_oct2026_summary.txt` (5 correct sentences) |
| 2 | **Organize the reports folder** by my own rule | Look and propose a plan → `mkdir` 4 folders → move + rename CSVs → summaries → script + archive → build `INDEX.txt` | Its plan put the bad attempt in `summaries` and listed one file in two folders. I corrected the plan before letting it move anything. Found a leftover broken file (`.bt`) and archived it. | `runs/task2_INDEX.txt` |
| 3 | **Compare October vs. November** (gather → process → save) | Run the script on both months → save stats files → write a comparison → refresh the index | First comparison said "about 5 meetings" and "about 6 meetings" (really 26 and 30). After I gave it the exact numbers from the stats files, the facts were right but the line was duplicated. I used `sed '2d'` on purpose, since it is safe even if Hermes runs it twice. | `runs/task3_summaries/2026-10_vs_2026-11.txt` |

**Main finding from the data:** attendance dropped from about 8 out of 10 in October to about 7 out of 10 in November, and College Writing dropped the most, from about half to about 3 out of 10.

**How I directed the agent (goal → tool calls → review loop):**

1. **Give a goal.** I started tasks with a goal and asked for a plan first (Task 2: "look at the folder and propose a plan, do not move anything yet").
2. **Watch what it did.** Hermes' Telegram replies show its tool calls, or say "done".
3. **Verify over SSH.** After every step I ran `cat`, `ls`, `grep -c`, or `head` myself. Every check is in `runs/ssh_checks.txt`, labeled CORRECT or WRONG.
4. **Correct course.** When it was wrong I told it exactly what was wrong and why, then checked again.

When goals alone kept failing, I changed how I drove it:

- `/reset` before each task, because long chats confused the small model.
- **One step per message.** Long requests got cut off ("Response truncated") or failed.
- **Write 2 sentences at a time** with `echo "..." >>`, because long `write_file` calls were garbled and replaced with nothing (the log showed `Unrepairable tool_call arguments`).
- **Use commands that are safe to run twice**, because Hermes sometimes sent the same command twice.
- **Make the script do the math.** When Hermes calculated on its own it guessed numbers and even invented instructor names ("Sarah Thompson", "John Doe"). The skill now requires it to use only the script's output.
- **Give it the facts when it keeps guessing.** When corrections didn't stick, I sent Hermes the exact sentences or numbers to write, taken from the script's output. Hermes did the file work (emptying, appending, fixing lines), but the final wording of those sentences came from me, not from Hermes. This happened in the November skill run, the October rebuild (task 1), and the comparison (task 3).

**Hermes vs. Claude Code:**

| | Similar | Different |
|---|---|---|
| **The loop** | Both are harnesses around a model: the model proposes tool calls, the harness runs them, results come back. | Claude Code ran tool calls reliably. Hermes' small model sometimes typed the tool call as text instead of running it, or claimed it ran something it didn't. |
| **Tools** | Both can run terminal commands and read/write files. | Hermes had no web search in this lab. Claude Code works on my own machine and files. |
| **Permissions** | Both ask before risky commands. Hermes showed "Command Approval Required" with Approve Once / Always. | — |
| **Skills** | Both use the same `SKILL.md` format with YAML frontmatter. | Hermes keeps a cached skill list, so a skill written as a plain file was not listed until I loaded it by name with `skill_view`. Skills must sit inside a category folder. |
| **Memory** | — | Hermes has **persistent memory**: it saved "always use real line breaks" on Dec 2 and still had it later (see `runs/ssh_checks.txt`). But on Dec 4 it still wrote `\n`, so the memory was saved but not always followed. |
| **Where it runs** | — | Hermes runs 24/7 on a **server I don't control**, and I reach it from my phone over Telegram. When the model's context window was too small, or requests failed, only the instructor could fix it. With Claude Code I control the machine and the settings. |

**Connection to my final project:**

My Week-13 outline planned an agentic part, and as a graduate student my final project needs **both an MCP server and an Agent Skill**. This lab confirms that choice. The biggest lesson was that the model got numbers and names wrong whenever it worked from memory, and became reliable only when a **script did the real work** and the skill told it to use only that output. So in my final project the skill will describe the workflow, and the **MCP server's tools** will fetch and calculate the real data, so the model never has to guess.

**Project files:**

- `skill/plain-usage-report/` — the skill copied from the server
  - `SKILL.md` — the skill instructions with YAML frontmatter
  - `summarize.py` — the script the skill runs (headered)
- `runs/` — transcripts, logs, and output files
  - `00_setup_sample_data.txt` — first chats, sending the sample CSV
  - `01_build_skill.txt`, `02_build_skill.txt` — creating the skill
  - `03_skill_debugging.txt` — fixing `summarize.py` (guessed column names, running-total bug, made-up names)
  - `04_skill_loading_problem.txt` — Hermes not listing the skill, context errors
  - `05_skill_used.txt` — the skill loaded with `skill_view` and used in a new conversation
  - `06_task1_october_report.txt` — automation task 1
  - `07_task2_organize_files.txt` — automation task 2
  - `08_task3_compare_months.txt` — automation task 3
  - `ssh_checks.txt` — every SSH check I ran to verify Hermes, plus the persistent memory proof
  - `zoom_meetings_nov2026_summary.txt`, `zoom_meetings_oct2026_summary.txt` — final summaries
  - `oct_summary_bad_attempt.txt` — the wrong October summary, kept as evidence
  - `task2_INDEX.txt`, `task3_INDEX.txt` — the folder index after tasks 2 and 3
  - `task3_summaries/` — stats files, summaries, and the October vs. November comparison
- `sample_data/` — the fake input data
  - `zoom_meetings_nov2026.csv` — 30 fake meetings
  - `zoom_meetings_oct2026.csv` — 26 fake meetings

## Getting Started

### Dependencies

* A Hermes container on the course server (server address, SSH port, and password from the instructor)
* An SSH client. Windows PowerShell and Linux both have `ssh` and `scp` built in.
* A Telegram account (phone app, desktop app, or web.telegram.org)
* Python 3.12 or newer, only if you want to run `summarize.py` on your own computer (it uses only the standard library)

### Installing

1. Clone the repository:

```
git clone https://github.com/kchorn0/hermeslabKyleHorn.git
cd hermeslabKyleHorn
```

2. Log in to your Hermes container (replace `SERVER-IP` and the port with your own):

```
ssh hermes@SERVER-IP -p 2210
```

3. Connect your own Telegram bot:
   * In Telegram, message **@BotFather**, send `/newbot`, and copy the token.
   * Message **@userinfobot** and copy your numeric user id.
   * In SSH, run `nano /opt/data/.env`, remove the `#` from the two lines below, fill them in, and save (Ctrl+O, Enter, Ctrl+X):

```
TELEGRAM_BOT_TOKEN=your-token-here
TELEGRAM_ALLOWED_USERS=your-numeric-id
```

   * Within about 15 seconds the gateway starts. Message your bot, then send `/sethome`.

**Never commit or share your bot token.** If it leaks, send `/revoke` to @BotFather and update `.env`.

### Executing program

1. Create the folders on the server, because `scp` fails with "No such file or directory" if a folder does not exist yet. Run this on **your own computer** (not inside SSH):

```
ssh -p 2210 hermes@SERVER-IP "mkdir -p /opt/data/reports /opt/data/skills/data-science"
```

2. Copy the sample data and the skill to the server, also from **your own computer**:

```
scp -P 2210 sample_data/zoom_meetings_nov2026.csv hermes@SERVER-IP:/opt/data/reports/
scp -P 2210 -r skill/plain-usage-report hermes@SERVER-IP:/opt/data/skills/data-science/
```

3. In Telegram, start a fresh conversation with `/reset`. Hermes asks you to confirm, so tap **Approve Once** (or reply `/approve`). Then load the skill by name:

```
Use your skill_view tool to load the skill plain-usage-report. Reply with only its description line.
```

4. Use the skill:

```
Now follow that skill's steps on /opt/data/reports/zoom_meetings_nov2026.csv
```

5. Check the result over SSH. Do not trust "done" without checking:

```
cat /opt/data/reports/zoom_meetings_nov2026_summary.txt
```

6. (Optional) Run the script on your own computer to get the answer key:

Windows (PowerShell):

```
python skill/plain-usage-report/summarize.py sample_data/zoom_meetings_nov2026.csv
```

Linux (bash):

```
python3 skill/plain-usage-report/summarize.py sample_data/zoom_meetings_nov2026.csv
```

Expected output for November: 30 meetings, 2020 minutes, 68.66% attendance, College Writing under 50%, long meeting ZM-1012 (Project Management, Dr. Morgan Ellis, 2026-11-10), empty meeting ZM-1005 (Intro to Programming, Dr. Avery Lane, 2026-11-04).

## Help

* **Every message fails with "Model ... has a context window of 32,768 tokens"** — a server-side model setting. Only the instructor can fix it; send them the last lines of `/opt/data/logs/errors.log` and your SSH port.
* **`errors.log` shows HTTP 400 "you requested 65536 output tokens"** — also a server-side setting (Hermes asked for a reply as big as the model's whole context window), which caused cut-off replies and "Context compression failed". Report it to the instructor with the log lines and your SSH port; meanwhile use `/reset` and short single-step messages.
* **"No home channel is set"** — send `/sethome` to your bot.
* **A file is one long line with `\n` in it** — Hermes wrote the literal text. Have it run `sed -i 's/\\n/\n/g' <file>`, then check with `grep -c`.
* **Hermes says "saved" but the file is empty** — long `write_file` calls get garbled (`Unrepairable tool_call arguments` in `errors.log`). Have it write 2 sentences at a time with `echo "..." >> <file>`.
* **A line appears twice, or a delete removes too much** — Hermes sometimes sends the same command twice. Use commands that are safe to repeat, like `sed -i '2d'` instead of `sed -i '$d'`.
* **"Response truncated due to output length limit"** — ask for one small step per message and tell it to reply with one word.
* **"Context length exceeded"** — send `/reset` and start a fresh conversation.
* **Hermes says the skill does not exist** — skills must be inside a category folder (`/opt/data/skills/data-science/<skill>/SKILL.md`), and Hermes keeps a cached skill list. Load it by name with `skill_view`.
* **Hermes makes up names or numbers** — tell it to run `summarize.py` and use only that output.
* **`hermes: command not found` in SSH** — talk to Hermes through Telegram. Use SSH for checking files.
* **`scp` says "Invalid argument" on Windows** — remove a trailing `\` before the closing quote in the destination path.
* **`scp` says "No such file or directory"** — the destination folder does not exist yet. Create it first with `mkdir`.
* **"Host key changed" after a container rebuild** — run `ssh-keygen -R "[SERVER-IP]:2210"`, then reconnect.

## Authors

Kyle Horn (kchorn@mail.fhsu.edu)

## Acknowledgments

Inspiration, code snippets, etc.

* Hermes Lab assignment, Student Guide, and Week 15 announcement (Professor Zeller)
* Hermes Agent and its skills format
* Claude Code skills documentation (SKILL.md and YAML frontmatter)
* My Week 14 Claude Code skill (`weekly-update`), which was my first take on the same skill idea

## AI Usage

**What AI helped with:** This assignment used two AI tools. **Hermes**, the agent being graded, did the work on the server: it saved the sample CSVs, wrote and later fixed `summarize.py`, created and moved the skill, wrote the summaries, organized the reports folder, ran the month comparison, and saved a memory. I used **Claude Code** as a step-by-step guide while I drove Hermes. At my request it broke the assignment into small steps, drafted the messages I sent to Hermes, generated the fake October and November Zoom data, drafted the wording of the SKILL.md, calculated answer keys so I could check Hermes' numbers, and read my `errors.log` to explain failures (the 32K context limit, the 65,536 output-token errors, and the `Unrepairable tool_call arguments` warnings). It also helped me assemble `runs/ssh_checks.txt` from the SSH outputs I collected, and drafted this README.

**What I personally did:** I chose the skill idea from a real problem at my job: turning long usage reports into something non-technical users can understand. I came up with the fake data concept (a "Class Zoom Meetings" report with fake courses, fake instructors, and dates from the last month) and asked for more realistic course codes. I set up my own Telegram bot and `.env`, and kept the token out of every chat, screenshot, and file. I sent every message to Hermes myself, and after each step I logged in over SSH and verified the result instead of trusting "done", which is how I caught the empty files, the `\n` bug, the duplicate commands, and the made-up numbers and names. When Hermes broke, I reported it to my instructor with the log and my port, and kept working with the workarounds that succeeded. I decided to keep the bad attempts as evidence, saved every transcript as I went, and made all of the repository's commits and pushes. I also set limits on how the AI assistant worked: it had to show me any file's content before creating it, give me one instruction at a time, and ask before reading folders outside this project.

**What AI did that I changed/modified:** Most of Hermes' first attempts were wrong, and I corrected each one. It saved files with the literal text `\n`, so I had it fix them with `sed`. `summarize.py` first guessed column names that did not exist, then flagged Intro to Programming as low attendance because it checked a running total inside the loop; I found the exact lines over SSH and had it move the check after the loop. Its summaries invented instructors ("Sarah Thompson", "John Doe") and wrong totals ("100 hours", "about 5 meetings"), so I changed the skill to require using only the script's output. When its wording still came out wrong, I stopped asking it to fix itself and sent it the exact sentences to write, taken from the script's output (drafted with Claude Code's help), and checked each one over SSH. Its Task 2 plan put files in the wrong folders, and I corrected the plan before it moved anything. From Claude Code, I had the course codes made more realistic, cut down its multi-part instructions when they conflicted with each other, kept my own version of the script header, and chose to leave the skill-debugging details out of the SSH log. AI drafted the initial README content, which I reviewed and edited myself.

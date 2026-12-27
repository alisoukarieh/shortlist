# Shortlist

Shortlist turns Claude into the manager of one person's job search. You write to Claude. It finds jobs, removes the bad
matches, shows you a table, writes a CV and a letter for the jobs you choose, helps you apply, and follows the answers.

It runs on your Mac. Your profile, your jobs and your documents stay in files in this folder.

## How a day looks

> **You:** Find new jobs
>
> **Claude:** I found 9 jobs that suit you. The best ones:
>
> | No. | Match | Job | Company | Place | Contract and pay |
> |---|---|---|---|---|---|
> | 4 | 5/5 | Office manager | Example Studio | Paris | Permanent, €38,000 to €42,000 |
> | 10 | 4/5 | HR assistant | Example Group | Lyon | One year, pay not stated |
>
> Which numbers do you want?
>
> **You:** 4. Remove the rest. Write the CV and the letter.
>
> **Claude:** They are ready. Please check each fact. The offer asks for Spanish, and your profile does not have it.

The full table is always in `jobs.md`: jobs to choose, applications, emails to check, and what was removed and why.

## What you can ask

- **"Find new jobs."** Claude reads your job alert emails, searches job websites, and checks the companies you like.
  If the connection drops, say "continue". It reads only what is missing.
- **"Turn on CVs and letters."** Claude then writes them for each job you keep. They are off at the start. Tell Claude how you want
  them ("shorter", "less formal"), and it saves your style for the next ones.
- **"Help me apply to job 4."** With a browser connected, Claude fills in the form. You check it and press Send yourself.
- **"Add this website"**, **"Stop searching Indeed"**, **"I had an answer for job 4"**, **"Why did you remove job 7?"**

## What you need

| | What for | Needed? |
|---|---|---|
| A Mac with macOS 13 or later | Shortlist uses Safari and other Mac tools. It does not run on Windows or Linux. | Yes |
| Apple's command line tools | They contain Python and Git. Free. Your Mac offers to install them. | Yes |
| [Claude Code](https://code.claude.com/docs/en/setup) and a paid Claude plan | The `claude` command does the search, also if you chat in the Claude app. | Yes |
| [Spark Desktop](https://sparkmailapp.com) with its command line tool | Reads job alerts and answers in your emails. The free Spark plan is enough. | Recommended |
| [Google Chrome](https://www.google.com/chrome/) and the [Claude extension](https://chromewebstore.google.com/detail/claude/fcoeoabgfenejglbffodgkkbkcdhcgfn) | Fills in forms, and reads websites that need clicks. | Optional |

There is nothing else to install: no packages, no database, no API key.

**The built-in job websites are French:** Meteojob, Talent.com, Indeed, HelloWork and France Travail. In another country, ask Claude to turn
them off and to add the websites you use.

## Set it up

1. Open **Terminal** (press `⌘ Space`, type "Terminal", press Return).
2. Install Claude Code. Paste this line and press Return:

   ```bash
   curl -fsSL https://claude.ai/install.sh | bash
   ```

3. Close Terminal and open it again. Type `claude auth login`, press Return, and sign in. Then type `claude` and press Return.
4. Paste this. Claude does the technical steps and asks you the questions:

   ```text
   Help me set up Shortlist on this Mac: https://github.com/alisoukarieh/shortlist

   I am not technical. Use short, plain sentences. Go one step at a time, and wait for me when I have
   something to do. Do every step you can do yourself. Check each step before you go to the next one.

   1. Check that this is a Mac with macOS 13 or later. Check that Apple's command line tools are installed
      (xcode-select -p). If not, run xcode-select --install and tell me what to press.
   2. Get the code into ~/Shortlist with git clone. If that folder exists already, do not overwrite it:
      ask me first. Then read README.md and AGENTS.md in that folder.
   3. In ~/Shortlist, run python3 app/shortlist.py check. It prints what is connected. Use it after each step below.
   4. Ask if I want Shortlist to read my job emails. If yes, help me install Spark Desktop, add my email
      account, and turn on its command line tool (in Spark: Settings > AI Agents > Set Up CLI).
      Then tell me how to turn on job alert emails on the job websites I use.
   5. Ask if I want you to fill in application forms. If yes, help me install Google Chrome and the
      Claude extension, and sign in to the extension with the same Claude account.
   6. Fill in my profile with me, as AGENTS.md says. Ask if I have a CV. Use only what I tell you or what my
      CV says. Show me the result and correct it with me.
   7. Ask if I want a CV and a letter for each job I keep, and how they should sound. Save it.
   8. Ask which companies I like, find the page where each one lists its jobs, and add them. If I do not look
      for a job in France, turn off the French job websites and add the ones I use.
   9. Tell me to close this window, double-click Start.command in the Shortlist folder, and write "Find new jobs".
      Tell me that the Mac will ask to control Safari, and that I should press Allow.

   Rules: never ask me for a password or a code, I type those myself. Never send an application. Never upload
   my profile, my CV or my jobs anywhere. At the end, tell me what works and what does not.
   ```

## Use it each day

Double-click `Start.command`. It opens Claude in this folder. The first time, Claude asks if you trust the folder: say yes.

You can also use the **Claude app**: open the **Code** tab, choose **Local** and this folder, then write "Hello".

A search takes several minutes. A Safari window opens and closes by itself: leave it open. Spark must be open too.

## If something does not work

Tell Claude what you see. It can check most of these itself.

| Problem | What to do |
|---|---|
| The Mac refuses to open `Start.command` | This happens when you download the ZIP. Open **System Settings > Privacy & Security** and press **Open Anyway**, or use `git clone`. |
| Claude is not signed in | Type `claude auth login` in Terminal. |
| A website asks if you are a person | Answer in the Safari window, then write "continue". |
| Safari does not open pages | Open **System Settings > Privacy & Security > Automation** and let Terminal (or Claude) control Safari. |
| Claude does not find Chrome | Open Chrome, then check that the extension is on. Restart Chrome the first time. |

## The folder

```text
Start.command         opens Claude here
AGENTS.md             what Claude does for each request
jobs.md               the table with the numbers             made by Shortlist
settings.json         websites, emails, CV and letter on or off   Claude edits it for you
profile/
  profile.md          who you are and what you want          you and Claude
  writing-style.md    how your CVs and letters sound         you and Claude
documents/            one folder for each job: CV and letter
days/                 the saved jobs and applications
app/                  the commands Claude uses, and its steps for forms, documents and websites
```

## Your data

- `profile/`, `days/`, `documents/`, `jobs.md` and `settings.json` hold everything about you. Git ignores them, so they are never part of a commit.
- To make a backup, copy the whole folder.
- Claude gets your profile and the files it names, the job offers, your job alert emails, and emails that name a company you applied to.
  Shortlist reads nothing else in your mailbox.
- Job websites get your search words and your town.

## Good to know

- **Claude never presses Send.** This is an instruction, not a lock, so watch the form.
- **Check each CV and letter.** Claude must use only facts from your profile, but it can make mistakes.
- **Some websites do not want programs to read them.** Indeed, HelloWork and France Travail ask programs not to read their
  search pages. Shortlist opens a few of them slowly in Safari. LinkedIn's rules do not allow automatic reading either:
  Shortlist opens the jobs from your alert emails once, without your account. You decide if you accept this. Claude can turn each one off.
- **Descriptions can be missing.** Indeed and France Travail do not show Shortlist the full text. Open the link in the table.
- **It uses your Claude plan.** Each search, each chat and each document counts in the limits of your plan.
- **The browser parts are new.** Filling in forms and reading websites with clicks are not tested from start to end yet.

## For developers

- Claude is the interface. `app/shortlist.py` is its memory and its tools: the same work each time, with fewer tokens. It uses only
  Python's standard library (3.9 or later). Run it without a command to see the list.
- Offers and emails are first read by a Claude that has no tools, so a text in an offer cannot make it do anything.
- `python3 app/test.py` runs the tests. They use no network and no account.
- `git pull` gets the newest version. Your data does not change.
- If you use bb, run `python3 app/shortlist.py use-bb` inside a bb thread to use its Claude accounts for the search.
  Claude in Chrome still needs a direct sign-in.

# Shortlist

Shortlist turns Claude into the manager of one person's job search. You write to Claude. It finds jobs, removes the bad
matches, shows you a table, writes a CV and a letter for the jobs you choose, helps you apply, and follows the answers.

It runs on your Mac. Your profile, your jobs and your documents stay in files in this folder.

## How a day looks

> **You:** Find new jobs
>
> **Claude:** I found 9 jobs that suit you. The best ones:
>
> | No. | Match | Job | Company | Place | Posted | Applicants | Contract and pay |
> |---|---|---|---|---|---|---|---|
> | 4 | 5/5 | Office manager | Example Studio | Paris | today | 12 | Permanent, €38,000 to €42,000 |
> | 10 | 4/5 | HR assistant | Example Group | Lyon | yesterday | | One year, pay not stated |
>
> Which numbers do you want?
>
> **You:** 4. Remove the rest. Write the CV and the letter.
>
> **Claude:** They are ready. Please check each fact. The offer asks for Spanish, and your profile does not have it.

The full table is always in `jobs.md`: jobs to choose, applications, emails to check, and what was removed and why.
"Posted" and "Applicants" stay empty when the website does not say it.

## Only new jobs

Shortlist starts on the day of your first search. It shows only jobs posted that day, and never older ones. After that, each search
covers all the days since the last one, up to 30 days. If you skip Tuesday, the search on Wednesday also covers Tuesday.

- If a website gives no date for a job, Shortlist keeps the job when the website's own date filter found it.
- Most company pages show no dates. The first visit remembers what is there. The next visits show what is new.

## What you can ask

- **"Find new jobs."** Claude reads your job alert emails, searches job websites, and checks the companies you like.
  If the connection drops, say "continue". It reads only what is missing.
- **"Turn on CVs and letters."** Claude then writes them for each job you keep. They are off at the start. Tell Claude how you want
  them ("shorter", "less formal"), and it saves your style for the next ones.
- **"Help me apply to job 4."** Claude opens the form in Safari and fills in what it can. You check it, complete it and press Send yourself.
  You can also open the form in Safari and say "fill in this page", or send its link.
- **"Add this website"**, **"Stop searching Indeed"**, **"I had an answer for job 4"**, **"Why did you remove job 7?"**

## What you need

| | What for | Needed? |
|---|---|---|
| A Mac with macOS 13 or later | Shortlist uses Safari and other Mac tools. It does not run on Windows or Linux. | Yes |
| Apple's command line tools | They contain Python and Git. Free. Your Mac offers to install them. | Yes |
| The [Claude app](https://claude.com/download) and a paid Claude plan | You talk to Claude there, in the Code tab. | Yes |
| [Claude Code](https://code.claude.com/docs/en/setup), the `claude` command | It reads the offers during a search. The setup installs it. | Yes |
| [Spark Desktop](https://sparkmailapp.com) with its command line tool | Reads job alerts and answers in your emails. The free Spark plan is enough. | Recommended |
| [Google Chrome](https://www.google.com/chrome/) and the [Claude extension](https://chromewebstore.google.com/detail/claude/fcoeoabgfenejglbffodgkkbkcdhcgfn) | Reads the few websites that show their jobs only after a click. | Optional |

There is nothing else to install: no packages, no database, no API key.

**The built-in job websites are French:** Meteojob, Talent.com, Indeed, HelloWork and France Travail. In another country, ask Claude to turn
them off and to add the websites you use.

## Set it up

1. Install the [Claude app](https://claude.com/download), open it and sign in.
2. Open the **Code** tab. Choose **Local**, and your home folder.
3. Paste this. Claude does the technical steps and asks you the questions:

   ```text
   Help me set up Shortlist on this Mac: https://github.com/alisoukarieh/shortlist

   I am not technical. Use short, plain sentences. Go one step at a time, and wait for me when I have
   something to do. Do every step you can do yourself. Check each step before you go to the next one.

   1. Check that this is a Mac with macOS 13 or later. Check that Apple's command line tools are installed
      (xcode-select -p). If not, run xcode-select --install and tell me what to press.
   2. Check that the claude command is installed. If not, install it: curl -fsSL https://claude.ai/install.sh | bash
      Then run claude auth status. If it is not signed in, tell me to open Terminal, type claude auth login and sign in.
   3. Get the code into ~/Shortlist with git clone. If that folder exists already, do not overwrite it:
      ask me first. Then read README.md and AGENTS.md in that folder.
   4. In ~/Shortlist, run python3 app/shortlist.py check. It makes my personal files and prints what is connected.
      Check that these exist: profile/profile.md, profile/writing-style.md, learnings.md, settings.json, days/, Start.inetloc.
      Run it again after each step below.
   5. Ask if I want Shortlist to read my job emails. If yes, help me install Spark Desktop, add my email
      account, and turn on its command line tool (in Spark: Settings > AI Agents > Set Up CLI).
      Then tell me how to turn on job alert emails on the job websites I use.
   6. Ask if I want you to fill in application forms in Safari. If yes, first tell me that this setting lets the
      apps I allow to control Safari act in my open pages. Then help me turn it on: Safari > Settings > Advanced >
      "Show features for web developers", then Developer > "Allow JavaScript from Apple Events".
      Do not install Google Chrome now. It is only for websites that need clicks.
   7. Ask me for ALL the information Shortlist needs, as "First use" in AGENTS.md says: my CV, who I am, what I
      want and refuse, my answers for application forms, if I want CVs and letters and how they should sound,
      and the companies and websites I like. A few questions at a time. Use only what I tell you or what my CV
      says. Go on until python3 app/shortlist.py show says that the profile is complete. Then show me the
      result and correct it with me.
   8. For each company I like, find the page where it lists its jobs, and add it. If I do not look for a job
      in France, turn off the French job websites and add the ones I use.
   9. Tell me to double-click Start in the Shortlist folder, to send "Hello", then to write "Find new jobs".
      Tell me that the Mac will ask to control Safari, and that I should press Allow. Tell me that the first
      search shows only the jobs of today.

   Rules: never ask me for a password or a code, I type those myself. Never send an application. Never upload
   my profile, my CV or my jobs anywhere. At the end, tell me what works and what does not.
   ```

## Use it each day

Double-click **Start** (`Start.inetloc`) in the Shortlist folder. The Claude app opens in this folder, with "Hello" already written: press Send.
If Claude asks to confirm the folder, say yes. You can drag Start to the right side of the Dock.

A search takes several minutes. A Safari window opens and closes by itself: leave it open. Spark must be open too.

## If something does not work

Tell Claude what you see. It can check most of these itself.

| Problem | What to do |
|---|---|
| There is no Start file, or it opens the wrong folder | Ask Claude to run a check in the Shortlist folder. That makes the file again. You need this after you move the folder. |
| Claude is not signed in | Type `claude auth login` in Terminal. |
| A website asks if you are a person | Answer in the Safari window, then write "continue". |
| Safari does not open pages | Open **System Settings > Privacy & Security > Automation** and let Terminal (or Claude) control Safari. |
| Safari does not let Shortlist fill in forms | In Safari, open **Settings > Advanced** and turn on "Show features for web developers". Then open **Developer** and turn on "Allow JavaScript from Apple Events". |
| Some fields of a form stay empty | Fill them in yourself. Some home-made menus and date fields do not work with Shortlist. |
| Claude does not find Chrome | Open Chrome, then check that the extension is on. Restart Chrome the first time. |

## The folder

```text
AGENTS.md             what Claude does for each request
app/                  the commands Claude uses, and its steps for forms, documents and websites
```

**Your personal files.** Shortlist cannot work without them, but you will not see them on GitHub: `.gitignore` keeps them on your Mac.
The first command makes them, and Claude fills them in with you during the setup. Do not delete them.

| File | What it holds | Who makes it |
|---|---|---|
| `profile/profile.md` | Who you are, what you want, your answers for forms | Made empty at the setup, filled in by you and Claude |
| `profile/writing-style.md` | How your CVs, letters and answers in forms sound | Made at the setup with a good start, changed by you and Claude |
| `profile/` your CV | Your own file, such as `CV.pdf` | You |
| `learnings.md` | What works and what fails on each website | Made at the setup, Claude adds to it |
| `settings.json` | Websites, emails, CV and letter on or off | Made at the setup, changed by Claude |
| `days/` | The saved jobs and applications | Each search |
| `jobs.md` | The table with the numbers | Each search |
| `documents/` | One folder for each job: CV and letter | Claude, when you ask |
| `Start.inetloc` | Opens the Claude app here | Made at the setup |

## Your data

- The personal files above hold everything about you. Git ignores them, so they are never part of a commit.
- To make a backup, copy the whole folder.
- Claude gets your profile and the files it names, the job offers, your job alert emails, and emails that name a company you applied to.
  Shortlist reads nothing else in your mailbox.
- Job websites get your search words and your town.

## Good to know

- **You press Send.** The script that fills in the form has no step to send it, and it stops a form that tries to send itself while it works.
  Claude also has the instruction never to send. Check the form before you press Send.
- **Some websites save your answers before Send.** Ashby keeps each answer while it is typed, and many websites receive the CV when it is
  attached. So ask Claude to fill in a form only when you want to apply.
- **The Safari setting for forms has a price.** With "Allow JavaScript from Apple Events" on, each app that you allow to control Safari can
  act in your open pages, also where you are signed in. You can turn it off when you do not apply.
- **Check each CV and letter.** Claude must use only facts from your profile, but it can make mistakes.
- **Some websites do not want programs to read them.** Indeed, HelloWork and France Travail ask programs not to read their
  search pages. Shortlist opens a few of them slowly in Safari. LinkedIn's rules do not allow automatic reading either:
  Shortlist opens the jobs from your alert emails once, without your account. You decide if you accept this. Claude can turn each one off.
- **Descriptions can be missing.** Indeed and France Travail do not show Shortlist the full text. Open the link in the table.
- **It uses your Claude plan.** Each search, each chat and each document counts in the limits of your plan.
- **Forms are tested on Greenhouse, Lever and Ashby**, up to Send, with false data. The town field of Lever stays for you. Other websites can work too.
  Reading websites with clicks in Chrome is not tested from start to end yet.

## For developers

- Claude is the interface. `app/shortlist.py` is its memory and its tools: the same work each time, with fewer tokens. It uses only
  Python's standard library (3.9 or later). Run it without a command to see the list.
- Offers and emails are first read by a Claude that has no tools, so a text in an offer cannot make it do anything.
- `python3 app/test.py` runs the tests. They use no network and no account.
- `git pull` gets the newest version. Your data does not change.
- If you use bb, run `python3 app/shortlist.py use-bb` inside a bb thread to use its Claude accounts for the search.
  Claude in Chrome still needs a direct sign-in.

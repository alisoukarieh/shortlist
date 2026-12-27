# Shortlist

Shortlist helps one person find a job. Press one button a day. It looks for new jobs, removes the bad matches,
shows you the rest as cards, and helps you apply.

It runs on your Mac. Your profile, your jobs and your applications stay in files in this folder.

![A job card with Drop and Keep buttons](docs/choose.png)

## What it does

1. **Collect.** It reads your job alert emails, searches job websites, and checks the company websites you add.
2. **AI check.** Claude compares each job with your profile, removes the bad matches, and says why.
3. **You choose.** Swipe right to keep a job, left to drop it.
4. **Apply.** Claude can fill in the form in Chrome. You check it and press Send yourself.

The Applications page follows each job you keep. Shortlist also reads the replies in your emails and updates the status.

![The Applications page with four columns: To send, Sent, Interview, Closed](docs/applications.png)

## What you need

| | What for | Needed? |
|---|---|---|
| A Mac with macOS 13 or later | Shortlist uses Safari, Terminal and other Mac tools. It does not run on Windows or Linux. | Yes |
| Apple's command line tools | They contain Python and Git. Free. Your Mac offers to install them. | Yes |
| [Claude Code](https://code.claude.com/docs/en/setup) and a paid Claude plan | The AI check. The free Claude plan does not include Claude Code. | Yes |
| [Spark Desktop](https://sparkmailapp.com) with its command line tool | Reads job alerts and replies in your emails. The free Spark plan is enough. | Recommended |
| [Google Chrome](https://www.google.com/chrome/) and the [Claude extension](https://chromewebstore.google.com/detail/claude/fcoeoabgfenejglbffodgkkbkcdhcgfn) | Fills in forms, and reads company websites that need clicks. | Optional |

There is nothing else to install: no packages, no database, no API key.

**The job websites are French:** Meteojob, Talent.com, Indeed, HelloWork and France Travail. In another country, turn them off
in Settings and use job alert emails and company websites. To add a job website, add it to `BOARDS` in `app/shortlist.py`.

## Set it up with Claude

This is the easy way. Claude does the technical steps and asks you the questions.

1. Open **Terminal** (press `⌘ Space`, type "Terminal", press Return).
2. Install Claude Code. Paste this line and press Return:

   ```bash
   curl -fsSL https://claude.ai/install.sh | bash
   ```

3. Close Terminal and open it again. Type `claude`, press Return, and sign in.
4. Paste this:

   ```text
   Help me set up Shortlist on this Mac: https://github.com/alisoukarieh/shortlist

   I am not technical. Use short, plain sentences. Go one step at a time, and wait for me when I have
   something to do. Do every step you can do yourself. Check each step before you go to the next one.

   1. Check that this is a Mac with macOS 13 or later. Check that Apple's command line tools are installed
      (xcode-select -p). If not, run xcode-select --install and tell me what to press.
   2. Get the code into ~/Shortlist with git clone. If that folder exists already, do not overwrite it:
      ask me first. Then read README.md in that folder. It has the details for the next steps.
   3. Run claude auth status. If I am not signed in, tell me how to sign in.
   4. Ask if I want Shortlist to read my job emails. If yes, help me install Spark Desktop, add my email
      account, and turn on its command line tool. Check it with: spark accounts
      Then tell me how to turn on job alert emails on the job websites I use.
   5. Ask if I want Claude to fill in application forms. If yes, help me install Google Chrome and the
      Claude extension, and sign in to the extension with the same Claude account.
   6. Start Shortlist: run ./Start.command in ~/Shortlist. Check that http://127.0.0.1:8377 answers.
   7. Fill in my profile. Ask me about my experience, the jobs I want, the places, the contract, the hours,
      the lowest pay, and what I do not want. Ask a few questions at a time. Ask if I have a CV, and copy it
      to ~/Shortlist/profile/. Then write ~/Shortlist/profile/profile.md. Keep its titles, and write the exact
      file name of my CV under "My files". Use only what I tell you or what my CV says. Never invent anything.
      Show me the result and correct it with me.
   8. Ask which companies I like. Find the page where each one lists its jobs, and tell me to add the link
      in Settings. If I do not look for a job in France, tell me to turn off the job websites there.
   9. Tell me to press "Find today's jobs". Tell me that the Mac will ask to control Safari, and that I
      should press Allow.

   Rules: never ask me for a password or a code, I type those myself. Never send an application. Never upload
   my profile, my CV or my jobs anywhere. At the end, tell me what works, what does not, and how to open
   Shortlist tomorrow.
   ```

## Set it up by hand

1. **Get the code.** In Terminal:

   ```bash
   git clone https://github.com/alisoukarieh/shortlist.git ~/Shortlist
   ```

   If the Mac asks to install the command line tools, press **Install**, wait, then run the line again.
2. **Install Claude Code** with the line from [the part above](#set-it-up-with-claude). Then run `claude auth login`.
3. **Start Shortlist.** Double-click `Start.command` in the `Shortlist` folder of your home folder.
   The page opens at <http://127.0.0.1:8377>.
4. **Fill in your profile.** In Settings, press **Open profile**. Write who you are, what you want and what you do not want.
   To add a CV, press **Open folder**, put the file there, and write its exact name in the profile under "My files".
   PDF, Word, RTF, text and Markdown files work.
5. **Connect your emails.** Install Spark Desktop and add your email account. In Spark, open **Settings > AI Agents** and press
   **Set Up CLI**. If you do not see it, get the newest version of Spark Desktop. Then turn on job alert emails on LinkedIn,
   Indeed, HelloWork or Welcome to the Jungle.
6. **Get help with forms.** Install Chrome and the Claude extension. Sign in to the extension with the same Claude account.
7. **Add companies.** In Settings, paste the page where a company lists its jobs.

Settings shows what is connected and what is missing.

## Use it each day

1. Double-click `Start.command`. If Shortlist runs already, this only opens the page.
2. Press **Find today's jobs**. It takes a few minutes. A Safari window opens and closes by itself: leave it open.
   The first time, the Mac asks if Terminal can control Safari. Press **Allow**.
3. Choose with the cards.
4. Open **Apply**. Press **Apply with Claude**, or open the job and apply yourself.

Spark must be open during the search, or Shortlist cannot read your emails.

## If something does not work

| What you see | What to do |
|---|---|
| The Mac refuses to open `Start.command` | This happens when you download the ZIP. Open **System Settings > Privacy & Security** and press **Open Anyway**, or use `git clone`. |
| "Claude is not signed in" | Press **Sign in** in Settings. |
| "Spark did not answer" | Open Spark, then press **Try again**. |
| A website asks if you are a person | Answer in the Safari window, then press **Try again**. |
| Safari does not open pages | Open **System Settings > Privacy & Security > Automation** and let Terminal control Safari. |
| "Company websites need clicks" | These pages show their jobs only after a click. Press **Read them with Claude**. This needs Chrome. |
| Claude does not find Chrome | Open Chrome, then check that the extension is on. Restart Chrome the first time. |

If Shortlist does not start, the reason is in `.run/log.txt`.

## Your data

- `profile/`, `days/` and `settings.json` hold everything about you. Git ignores them, so they are never part of a commit.
- To make a backup, copy the whole folder.
- Claude gets your profile and the files it names, the job offers, your job alert emails, and emails that name a company you applied to.
  Nothing else in your mailbox leaves the Mac through Shortlist.
- Job websites get your search words and your town.
- The page is open only to your own Mac.

## Good to know

- **Claude never presses Send.** This is an instruction, not a lock, so watch the form.
- **Some websites do not want programs to read them.** Indeed, HelloWork and France Travail ask programs not to read their
  search pages. Shortlist opens a few of them slowly in Safari. LinkedIn's rules do not allow automatic reading either:
  Shortlist opens the jobs from your alert emails once, without your account. You decide if you accept this.
  You can turn each website and each email alert off in Settings.
- **Descriptions can be missing.** Indeed and France Travail do not show Shortlist the full text. The card has an **Open job** link.
- **It uses your Claude plan.** Each search counts in the limits of your plan.
- **The two parts in Chrome are new.** Applying and reading company websites with Claude are not tested from start to end yet.

## Update or stop

```bash
cd ~/Shortlist
pkill -f app/shortlist.py   # stop
git pull                    # get the newest version, your data does not change
./Start.command             # start again
```

## For developers

- `app/shortlist.py` is the server and the daily search. It uses only Python's standard library (3.9 or later).
- `app/page.html` is the whole page, without a framework.
- `AGENTS.md` and `app/read-websites.md` tell Claude how to apply and how to read websites in Chrome.
- `python3 app/test.py` runs the tests. They use no network and no account.
- If you use bb, run `python3 app/shortlist.py use-bb` inside a bb thread to use its Claude accounts for the search.
  The parts in Chrome still need a direct sign-in.

The font is [Work Sans](https://github.com/weiweihuanghuang/Work-Sans), under the [SIL Open Font License](app/WorkSans-OFL.txt).

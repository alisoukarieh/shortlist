# Shortlist

Finds new jobs each day, removes bad matches, lets you choose with cards, and helps you apply.
Everything stays in files in this folder. Only the text that Claude checks leaves the Mac.

## Start

Double-click `Start.command`. The page opens at http://127.0.0.1:8377.

## Set up once

1. Fill in `profile/profile.md`. Add your CV to the same folder and write its file name in the profile.
2. Install [Claude Code](https://claude.com/claude-code), then press **Sign in** in Settings. It needs a paid Claude plan.
   If you use bb, run `python3 app/shortlist.py use-bb` inside a bb thread instead. **Apply with Claude** still needs **Sign in**.
3. Install Spark and turn on its command line tool. Turn on job alert emails on LinkedIn, Indeed and others.
4. To use **Apply with Claude**, install Chrome and the
   [Claude extension](https://chromewebstore.google.com/detail/claude/fcoeoabgfenejglbffodgkkbkcdhcgfn).

## Good to know

- `days/` holds one file per day. Copy the whole folder to make a backup.
- Some websites (Indeed, HelloWork, Welcome to the Jungle) block automatic reading. The card then uses the email text and the **Open job** link.
- LinkedIn's rules do not allow automatic reading. Shortlist opens each job page once, without your account, and stops when LinkedIn says no.
- Claude is told to never press Send. This is an instruction, not a lock, so watch the form.

Test the code: `python3 app/test.py`

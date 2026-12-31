# Emailer

Sends one email to everyone in a list, from a Gmail account.

1. `pip install python-dotenv`
2. Make a `.env` file with your address and a [Gmail app password](https://myaccount.google.com/apppasswords):
   ```
   S_USER_EM=you@gmail.com
   S_USER_AP=your app password
   ```
3. Make `temp.csv` with the columns `email` and `name`.
4. Write `SUBJECT` and `BODY` at the top of `masem.py`. `{name}` becomes each person's name.
5. `python masem.py`

If an address fails, the rest are still sent. Everyone who was not reached is saved in `temp_not_sent.csv`:
correct it, rename it to `temp.csv` and run again. Git ignores `.env` and both lists.

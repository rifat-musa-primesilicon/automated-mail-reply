# automated-mail-reply
It's a very silly and simple script with the ai making the reply and then some taking care of the sending. And that's it! :)



# Outlook AI Auto-Reply Bot

An **AI-powered email auto-responder** for Microsoft Outlook.
This script listens to your inbox, detects emails from specific senders, and sends professional, AI-generated replies — **all automated!**

Built using:

* **Microsoft Graph API** (for reading and sending emails)
* **MSAL** (for authentication with token caching)
* **Together AI** (for free AI-generated responses)

---

## Story

We wanted a simple solution to **automatically reply to specific emails in Outlook**.
Instead of manually checking and responding, this script does the job for you.

Here’s what we achieved:

* Authentication with Microsoft Graph (with token caching — no repeated logins!)
* AI-generated professional replies using **Together AI**
* Automatic detection of specific senders
* No duplicate replies (replied email IDs are stored)
* Ready for scheduled automation (e.g., cron jobs)

Now, you can run this once and let it take care of replying for you!

---

## Features

* **Token Caching** → Authenticate once, and reuse tokens until they expire.
* **Reply Only Once** → Tracks replied email IDs to avoid spamming.
* **Targeted Sender Replies** → Only reply to emails from specific people.
* **AI Responses** → Generates polite and professional replies via Together AI.
* **Scheduler Ready** → Can run on cron (Linux) or Task Scheduler (Windows).

---

## Project Structure

```
outlook-ai-auto-reply/
│
├── outlook_reader.py      # Main script
├── token_cache.bin        # Cached authentication token (ignored in Git)
├── replied_ids.txt        # Tracks replied email IDs (ignored in Git)
├── .gitignore             # Ignores sensitive files
└── README.md              # This file
```

---

## Usage

### 1 Install Requirements

```bash
python3 -m venv .venv
source .venv/bin/activate  # On Linux/Mac
# OR .venv\Scripts\activate on Windows

pip install msal requests
```

---

### 2 Set Your Credentials

Edit `outlook_reader.py`:

```python
CLIENT_ID = "your-azure-client-id"
TENANT_ID = "your-tenant-id"
API_KEY = "your-together-ai-api-key"
TARGET_SENDER = "person@example.com"
your_name = "Your Name"
```

---

### 3 Run the Script

```bash
python outlook_reader.py
```

On first run, it will ask you to authenticate via:

```
🔐 Please go to https://microsoft.com/devicelogin and enter code: XXXXXXX
```

After successful login, the token will be cached.

---

### 4 Automate with Scheduler

You can set up a scheduler to run every 10 seconds or minutes:

```bash
watch -n 10 python outlook_reader.py  # Linux
```

Or add it to **cron**:

```bash
*/1 * * * * /path/to/python /path/to/outlook_reader.py
```

---

## Security

* Your authentication token is cached locally in `token_cache.bin` (not uploaded to GitHub).
* All replied message IDs are stored in `replied_ids.txt` to prevent duplicate replies.
* API keys should **never** be committed; use `.gitignore`.

---

## Future Improvements

* [ ] Multi-sender support
* [ ] Reply templates based on email context
* [ ] Webhook-based email listener (instead of polling)
* [ ] Docker support

---

## Contributing

Pull requests are welcome! If you’d like to improve this project, fork it and submit a PR.

---

## License

Free to use and modify.

---

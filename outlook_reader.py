# outlook_reader.py

import msal
import requests
import json
import os

TOKEN_CACHE_FILE = 'token_cache.bin'
REPLIED_IDS_FILE = 'replied_ids.txt'

def generate_reply_with_togetherai(email_text):
    API_KEY = ""  # Replace with your actual key
    MODEL = "meta-llama/Llama-3-70b-chat-hf"  # Free model with good quality

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": MODEL,
        "max_tokens": 300,
        "temperature": 0.7,
        "top_p": 0.9,
        "messages": [
            {
                "role": "system",
                "content": "You are a helpful assistant that replies to professional emails in a polite and clear tone."
            },
            {
                "role": "user",
                "content": email_text
            }
        ]
    }

    response = requests.post("https://api.together.xyz/v1/chat/completions", headers=headers, data=json.dumps(payload))

    if response.status_code == 200:
        reply = response.json()["choices"][0]["message"]["content"].strip()
        # Clean common AI prefix lines
        prefixes = [
            "Here is a short, polite, professional email reply:",
            "Here is a polite and professional reply to the email:",
            "Here is a potential response:",
            "Here is a reply:",
        ]
        for prefix in prefixes:
            if reply.startswith(prefix):
                reply = reply[len(prefix):].strip()
                break
        return reply
    else:
        print("❌ Error from Together.ai:", response.text)
        return None

def send_reply(access_token, original_msg, ai_reply):
    send_endpoint = 'https://graph.microsoft.com/v1.0/me/sendMail'
    
    reply_subject = f"Re: {original_msg['subject']}"
    recipient = original_msg['from']['emailAddress']['address']

    message = {
        "message": {
            "subject": reply_subject,
            "body": {
                "contentType": "Text",
                "content": ai_reply
            },
            "toRecipients": [
                {
                    "emailAddress": {
                        "address": recipient
                    }
                }
            ]
        }
    }

    headers = {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }

    response = requests.post(send_endpoint, headers=headers, data=json.dumps(message))

    if response.status_code == 202:
        print(f"Reply sent to {recipient}")
    else:
        print(f"Failed to send reply: {response.status_code}")
        print(response.text)

# --- Main script starts here ---

# 🔐 Replace with your actual app info from Azure portal
CLIENT_ID = ''
TENANT_ID = ''
AUTHORITY = f'https://login.microsoftonline.com/{TENANT_ID}'
SCOPES = ['Mail.Read', 'Mail.Send']  # Added Mail.Send permission

# Load or create token cache
cache = msal.SerializableTokenCache()
if os.path.exists(TOKEN_CACHE_FILE):
    with open(TOKEN_CACHE_FILE, "r") as f:
        cache.deserialize(f.read())

app = msal.PublicClientApplication(
    CLIENT_ID,
    authority=AUTHORITY,
    token_cache=cache
)

# Try silent login first
accounts = app.get_accounts()
if accounts:
    result = app.acquire_token_silent(SCOPES, account=accounts[0])
else:
    result = None

if not result:
    # Silent login failed, use device flow
    flow = app.initiate_device_flow(scopes=SCOPES)
    if "user_code" not in flow:
        raise Exception("Failed to initiate device flow")

    print(f"Please go to {flow['verification_uri']} and enter code: {flow['user_code']}")
    result = app.acquire_token_by_device_flow(flow)

if not result or "access_token" not in result:
    print("Authentication failed.")
    print(result)
    raise Exception("Authentication failed")

# Save token cache to file
with open(TOKEN_CACHE_FILE, "w") as f:
    f.write(cache.serialize())

access_token = result['access_token']

# Load replied message IDs to avoid duplicates
try:
    with open(REPLIED_IDS_FILE, "r") as f:
        replied_ids = set(line.strip() for line in f)
except FileNotFoundError:
    replied_ids = set()

# Fetch recent emails
headers = {
    'Authorization': f"Bearer {access_token}",
    'Content-Type': 'application/json'
}

print("\nFetching your latest 50 emails...\n")
response = requests.get(
    'https://graph.microsoft.com/v1.0/me/messages?$top=50',
    headers=headers
)

data = response.json()

TARGET_SENDER = ""
your_name = ""

for i, message in enumerate(data.get('value', []), start=1):
    msg_id = message['id']
    sender_email = message['from']['emailAddress']['address']
    sender_name = message['from']['emailAddress'].get('name', sender_email)

    print(f"Processing email from {sender_email} with ID {msg_id}")
    if msg_id in replied_ids:
        print("-> Already replied. Skipping.")
        continue

    # Only reply if sender matches and message not replied yet
    if sender_email.lower() == TARGET_SENDER.lower():

        prompt = f"""Write a short, polite, professional email reply to the following email from {sender_name}.

Email content:
{message['bodyPreview']}

Do NOT include placeholders like [Sender's Name] or [Your Name]. 
Just write the reply as if you are {your_name} replying personally.
Do NOT include Suggested Reply:
 Here is a short, polite, professional email reply:
Just reply the message as if you are the sender.
"""

        reply = generate_reply_with_togetherai(prompt)

        if reply:
            reply = reply.replace("[Sender's Name]", sender_name).replace("[Your Name]", your_name)
            print(f"📬 MATCHED Email #{i}")
            print(f"From: {sender_email}")
            print(f"Subject: {message['subject']}")
            
            send_reply(access_token, message, reply)
            replied_ids.add(msg_id)
            print(f"Added message ID to replied_ids: {msg_id}")

# Save updated replied IDs
with open(REPLIED_IDS_FILE, "w") as f:
    for id in replied_ids:
        f.write(id + "\n")

print(f"Total replied messages saved: {len(replied_ids)}")

import re
import pandas as pd
import matplotlib.pyplot as plt
from collections import Counter

# ===============================
# WhatsApp Chat Analyzer
# ===============================

file_path = "whatsapp_chat.txt"   # change this to your exported WhatsApp file

# WhatsApp message pattern:
# 12/31/23, 9:45 PM - John: Hello
pattern = re.compile(
    r"^(\d{1,2}/\d{1,2}/\d{2,4}),\s(\d{1,2}:\d{2}\s?[APMapm]{0,2})\s-\s(.*)$"
)

messages = []
current_message = None

# -------------------------------
# Read and parse chat file
# -------------------------------
with open(file_path, "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        match = pattern.match(line)

        if match:
            if current_message:
                messages.append(current_message)

            date = match.group(1)
            time = match.group(2)
            rest = match.group(3)

            if ": " in rest:
                sender, message = rest.split(": ", 1)
            else:
                sender = "Group Notification"
                message = rest

            current_message = {
                "date": date,
                "time": time,
                "sender": sender,
                "message": message
            }
        else:
            if current_message:
                current_message["message"] += " " + line

if current_message:
    messages.append(current_message)

# -------------------------------
# Convert to DataFrame
# -------------------------------
df = pd.DataFrame(messages)

df["datetime"] = pd.to_datetime(
    df["date"] + " " + df["time"],
    errors="coerce",
    dayfirst=True
)

df = df.dropna(subset=["datetime"])

df["date_only"] = df["datetime"].dt.date
df["hour"] = df["datetime"].dt.hour
df["month"] = df["datetime"].dt.month_name()
df["day"] = df["datetime"].dt.day_name()

# -------------------------------
# Basic Analysis
# -------------------------------
total_messages = len(df)
messages_per_sender = df["sender"].value_counts()
messages_per_day = df.groupby("date_only").size()
messages_per_hour = df.groupby("hour").size()
messages_per_month = df.groupby("month").size()

# Sort months in calendar order
month_order = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
]
messages_per_month = messages_per_month.reindex(month_order).dropna()

# -------------------------------
# Top Words
# -------------------------------
stop_words = {
    "the", "is", "to", "and", "a", "i", "you", "it", "of", "for", "in",
    "on", "at", "this", "that", "was", "are", "with", "my", "me", "we",
    "he", "she", "they", "them", "be", "have", "has", "had", "or", "as"
}

all_words = []
for msg in df["message"]:
    words = re.findall(r"\b\w+\b", str(msg).lower())
    words = [w for w in words if w not in stop_words and len(w) > 2]
    all_words.extend(words)

top_words = Counter(all_words).most_common(10)

# -------------------------------
# Print Results
# -------------------------------
print("===== WHATSAPP CHAT ANALYSIS =====")
print("Total Messages:", total_messages)
print("\nMessages Per Sender:")
print(messages_per_sender)
print("\nTop 10 Words:")
for word, count in top_words:
    print(f"{word}: {count}")

# ===============================
# GRAPHS & CHARTS
# ===============================

# 1. Bar Graph - Messages per Sender
plt.figure(figsize=(8, 5))
messages_per_sender.plot(kind="bar")
plt.title("Messages Per Sender")
plt.xlabel("Sender")
plt.ylabel("Number of Messages")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# 2. Pie Chart - Sender Contribution
plt.figure(figsize=(7, 7))
messages_per_sender.plot(kind="pie", autopct="%1.1f%%")
plt.title("Sender Contribution")
plt.ylabel("")
plt.tight_layout()
plt.show()

# 3. Line Graph - Daily Activity
plt.figure(figsize=(12, 5))
messages_per_day.plot(kind="line", marker="o")
plt.title("Daily Chat Activity")
plt.xlabel("Date")
plt.ylabel("Messages")
plt.grid(True)
plt.tight_layout()
plt.show()

# 4. Hourly Activity Chart
plt.figure(figsize=(10, 5))
messages_per_hour.plot(kind="bar")
plt.title("Messages by Hour")
plt.xlabel("Hour of Day")
plt.ylabel("Number of Messages")
plt.xticks(rotation=0)
plt.tight_layout()
plt.show()

# 5. Monthly Activity Chart
plt.figure(figsize=(10, 5))
messages_per_month.plot(kind="bar")
plt.title("Monthly Activity")
plt.xlabel("Month")
plt.ylabel("Number of Messages")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# 6. Top Words Chart
words = [w for w, c in top_words]
counts = [c for w, c in top_words]

plt.figure(figsize=(10, 5))
plt.bar(words, counts)
plt.title("Top 10 Most Used Words")
plt.xlabel("Words")
plt.ylabel("Frequency")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

print("\nAll charts generated successfully.")
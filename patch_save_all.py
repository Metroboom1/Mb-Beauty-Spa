code = open("app.py").read()

save_code = '''
# === AUTO SAVE ALL DATA ===
import os, json, shutil, datetime
os.makedirs("data", exist_ok=True)
os.makedirs("backups", exist_ok=True)
os.makedirs("uploads", exist_ok=True)

def save_all_data():
    files = ["users.json","posts.json","messages.json","verification_requests.txt","settings.json","groups.json","stories.json"]
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    for f in files:
        if os.path.exists(f):
            shutil.copy(f, f"data/{f}")
            shutil.copy(f, f"backups/{stamp}_{f}")
    return True

def load_all_data():
    for f in ["users.json","posts.json","messages.json","settings.json","groups.json","stories.json"]:
        if not os.path.exists(f) and os.path.exists(f"data/{f}"):
            shutil.copy(f"data/{f}", f)
    if not os.path.exists("verification_requests.txt") and os.path.exists("data/verification_requests.txt"):
        shutil.copy("data/verification_requests.txt", "verification_requests.txt")

load_all_data()
try:
    save_all_data()
except:
    pass

@app.after_request
def auto_save_after(response):
    try:
        save_all_data()
    except:
        pass
    return response
# === END AUTO SAVE ===
'''

if "AUTO SAVE ALL DATA" not in code:
    code = code.replace("app = Flask(__name__)", "app = Flask(__name__)\n" + save_code, 1)
    print("Save system installed: 1 replacement(s)")
else:
    print("Save system already installed")

open("app.py", "w").write(code)
print("Done!")

code = open("app.py").read()

# 1) Insert Verify Me button on the Settings page
old = "<p>Settings page coming soon.</p><a href='/profile'><button>Back to Profile</button></a>"
new = "<p>Settings page coming soon.</p><a href='/verify'><button>Verify Me</button></a><a href='/profile'><button>Back to Profile</button></a>"
count = code.count(old)
code = code.replace(old, new)
print(f"Verify Me button inserted: {count} replacement(s)")

# 2) Add a simple /verify route before the app.run block
route = """
@app.route('/verify')
def verify():
    return page("<div class='card'><h3>Verify Me</h3><p>Verification coming soon.</p><a href='/settings'><button>Back to Settings</button></a></div>")

"""
if "def verify():" not in code:
    if "if __name__" in code:
        code = code.replace("if __name__", route + "if __name__", 1)
        print("Verify route added")
    else:
        code = code + route
        print("Verify route appended")

open("app.py", "w").write(code)
print("Done!")

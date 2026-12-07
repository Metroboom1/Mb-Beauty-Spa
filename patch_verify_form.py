code = open("app.py").read()

old = """@app.route('/verify')
def verify():
    return page("<div class='card'><h3>Verify Me</h3><p>Verification coming soon.</p><a href='/settings'><button>Back to Settings</button></a></div>")"""

new = """@app.route('/verify', methods=['GET', 'POST'])
def verify():
    if request.method == 'POST':
        data = (
            f"Full Name: {request.form.get('full_name','')}\\n"
            f"Username: {request.form.get('username','')}\\n"
            f"Email: {request.form.get('email','')}\\n"
            f"Phone: {request.form.get('phone','')}\\n"
            f"ID Type: {request.form.get('id_type','')}\\n"
            f"ID Number: {request.form.get('id_number','')}\\n"
            f"Reason: {request.form.get('reason','')}\\n"
            f"---\\n"
        )
        open('verification_requests.txt', 'a').write(data)
        return page("<div class='card'><h3>Verify Me</h3><p>Verification request sent successfully. We will review it soon.</p><a href='/settings'><button>Back to Settings</button></a></div>")
    form = \"\"\"
    <div class='card'>
    <h3>Verify Me</h3>
    <p>Fill in every detail below to send a verification request.</p>
    <form method='POST' action='/verify'>
    <input type='text' name='full_name' placeholder='Full Name' required><br><br>
    <input type='text' name='username' placeholder='Username' required><br><br>
    <input type='email' name='email' placeholder='Email Address' required><br><br>
    <input type='text' name='phone' placeholder='Phone Number' required><br><br>
    <select name='id_type' required>
    <option value=''>Select ID Type</option>
    <option value='National ID'>National ID</option>
    <option value='International Passport'>International Passport</option>
    <option value='Driver License'>Driver License</option>
    <option value='Voter Card'>Voter Card</option>
    </select><br><br>
    <input type='text' name='id_number' placeholder='ID Number' required><br><br>
    <textarea name='reason' placeholder='Why do you want to be verified?' required></textarea><br><br>
    <button>Send Verification Request</button>
    </form>
    <a href='/settings'><button>Back to Settings</button></a>
    </div>
    \"\"\"
    return page(form)"""

count = code.count(old)
code = code.replace(old, new)
print(f"Verify form installed: {count} replacement(s)")

open("app.py", "w").write(code)
print("Done!")

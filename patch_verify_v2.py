import re
code = open("app.py").read()

new_func = r'''
@app.route('/verify', methods=['GET', 'POST'])
def verify():
    if request.method == 'POST':
        data = (
            f"Full Name: {request.form.get('full_name','')}\n"
            f"Username: {request.form.get('username','')}\n"
            f"Email: {request.form.get('email','')}\n"
            f"Country: {request.form.get('country','')}\n"
            f"City: {request.form.get('city','')}\n"
            f"Phone: {request.form.get('country_code','')} {request.form.get('phone','')}\n"
            f"ID Type: {request.form.get('id_type','')}\n"
            f"ID Number: {request.form.get('id_number','')}\n"
            f"Reason: {request.form.get('reason','')}\n"
            f"---\n"
        )
        open('verification_requests.txt', 'a').write(data)
        return page("<div class='card'><h3>Verify Me</h3><p>Verification request sent successfully. We will review it soon.</p><a href='/settings'><button>Back to Settings</button></a></div>")
    form = """
    <div class='card'>
    <h3>Verify Me</h3>
    <p>Fill in every detail below to send a verification request.</p>
    <form method='POST' action='/verify'>
    <input type='text' name='full_name' placeholder='Full Name' required><br><br>
    <input type='text' name='username' placeholder='Username' required><br><br>
    <input type='email' name='email' placeholder='Email Address' required><br><br>
    <select name='country' id='country' required onchange='loadCities()'>
    <option value=''>Select Country / Region</option>
    <option>Nigeria</option><option>Ghana</option><option>Kenya</option><option>South Africa</option>
    <option>United States</option><option>United Kingdom</option><option>Canada</option>
    <option>United Arab Emirates</option><option>India</option><option>Other</option>
    </select><br><br>
    <select name='city' id='city' required>
    <option value=''>Select City</option>
    </select><br><br>
    <select name='country_code' required style='width:32%;display:inline-block'>
    <option value=''>Code</option>
    <option value='+234'>Nigeria +234</option><option value='+233'>Ghana +233</option>
    <option value='+254'>Kenya +254</option><option value='+27'>South Africa +27</option>
    <option value='+1'>USA/Canada +1</option><option value='+44'>UK +44</option>
    <option value='+971'>UAE +971</option><option value='+91'>India +91</option>
    <option value='+234'>+234</option>
    </select>
    <input type='text' name='phone' placeholder='Phone Number' required style='width:64%;display:inline-block'><br><br>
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
    <script>
    var cities = {
      'Nigeria': ['Lagos','Abuja','Port Harcourt','Ibadan','Kano','Enugu','Benin City','Kaduna','Jos','Other'],
      'Ghana': ['Accra','Kumasi','Tamale','Takoradi','Other'],
      'Kenya': ['Nairobi','Mombasa','Kisumu','Nakuru','Other'],
      'South Africa': ['Johannesburg','Cape Town','Durban','Pretoria','Other'],
      'United States': ['New York','Los Angeles','Houston','Chicago','Miami','Other'],
      'United Kingdom': ['London','Manchester','Birmingham','Liverpool','Other'],
      'Canada': ['Toronto','Vancouver','Montreal','Calgary','Other'],
      'United Arab Emirates': ['Dubai','Abu Dhabi','Sharjah','Other'],
      'India': ['Mumbai','Delhi','Bangalore','Chennai','Other'],
      'Other': ['Other']
    };
    function loadCities(){
      var c = document.getElementById('country').value;
      var s = document.getElementById('city');
      s.innerHTML = "<option value=''>Select City</option>";
      (cities[c]||[]).forEach(function(x){ var o=document.createElement('option'); o.text=x; o.value=x; s.add(o); });
    }
    </script>
    """
    return page(form)

'''

# Replace the whole old verify function (from @app.route('/verify' to next route or end)
pattern = r"@app\.route\('/verify'.*?return page\(form\)|@app\.route\('/verify'.*?return page\(.*?\)\s*"
m = re.search(pattern, code, flags=re.DOTALL)
if m:
    code = code[:m.start()] + new_func.strip() + "\n\n" + code[m.end():]
    print("Verify form v2 installed: 1 replacement(s)")
else:
    print("Verify function not found!")

open("app.py", "w").write(code)
print("Done!")

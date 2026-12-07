code = open("app.py").read()

countries = ["Nigeria","United States","United Kingdom","Ghana","South Africa","Kenya","India","Pakistan","Bangladesh","Canada","Australia","Germany","France","Spain","Italy","Netherlands","Belgium","Sweden","Norway","Denmark","Finland","Ireland","Portugal","Poland","Turkey","Saudi Arabia","United Arab Emirates","Qatar","Kuwait","Egypt","Morocco","Algeria","Tunisia","Ethiopia","Uganda","Tanzania","Cameroon","Ivory Coast","Senegal","Mali","Burkina Faso","Niger","Chad","Angola","Zambia","Zimbabwe","Botswana","Namibia","Mozambique","Madagascar","China","Japan","South Korea","Indonesia","Malaysia","Singapore","Thailand","Vietnam","Philippines","Brazil","Mexico","Argentina","Chile","Colombia","Peru","Venezuela","Russia","Ukraine","Other"]
opts = "".join([f"<option value='{c}'>{c}</option>" for c in countries])

old_region = "<input type='text' name='region' placeholder='Region' required><br><br>"
new_region = f"<select name='region' required><option value=''>Region/State - Select Country</option>{opts}</select><br><br>"
if old_region in code:
    code = code.replace(old_region, new_region, 1)
    print("Region/State country select added: 1 replacement(s)")
else:
    print("Region input not found or already updated")

codes = ["+234 Nigeria","+1 United States","+44 United Kingdom","+233 Ghana","+27 South Africa","+254 Kenya","+91 India","+92 Pakistan","+880 Bangladesh","+61 Australia","+49 Germany","+33 France","+34 Spain","+39 Italy","+31 Netherlands","+32 Belgium","+46 Sweden","+47 Norway","+45 Denmark","+358 Finland","+353 Ireland","+351 Portugal","+48 Poland","+90 Turkey","+966 Saudi Arabia","+971 United Arab Emirates","+974 Qatar","+965 Kuwait","+20 Egypt","+212 Morocco","+213 Algeria","+216 Tunisia","+251 Ethiopia","+256 Uganda","+255 Tanzania","+237 Cameroon","+225 Ivory Coast","+221 Senegal","+223 Mali","+226 Burkina Faso","+227 Niger","+235 Chad","+244 Angola","+260 Zambia","+263 Zimbabwe","+267 Botswana","+264 Namibia","+258 Mozambique","+261 Madagascar","+86 China","+81 Japan","+82 South Korea","+62 Indonesia","+60 Malaysia","+65 Singapore","+66 Thailand","+84 Vietnam","+63 Philippines","+55 Brazil","+52 Mexico","+54 Argentina","+56 Chile","+57 Colombia","+51 Peru","+58 Venezuela","+7 Russia"]
copts = "".join([f"<option value='{c.split()[0]}'>{c}</option>" for c in codes])

old_phone = "<input type='text' name='phone' placeholder='Phone Number' required><br><br>"
new_phone = f"<select name='country_code' required><option value=''>Country Code</option>{copts}</select><br><br><input type='text' name='phone' placeholder='Phone Number' required><br><br>"
if old_phone in code and "name='country_code'" not in code:
    code = code.replace(old_phone, new_phone, 1)
    print("Country code select added: 1 replacement(s)")
else:
    print("Phone input not found or already updated")

# Save country code + phone together
old_save = "f\"Phone: {request.form.get('phone','')}\\n\""
new_save = "f\"Phone: {request.form.get('country_code','')} {request.form.get('phone','')}\\n\""
if old_save in code:
    code = code.replace(old_save, new_save, 1)
    print("Save phone code updated: 1 replacement(s)")

# Update label Region -> Region/State in saved file
code = code.replace("f\"Region: {request.form.get('region','')}\\n\"", "f\"Region/State: {request.form.get('region','')}\\n\"")

open("app.py", "w").write(code)
print("Done!")

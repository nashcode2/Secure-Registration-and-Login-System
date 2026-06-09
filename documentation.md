**Secure Registration & Login System — Documentation**

Project: Secure Registration and Login System
Team: Napuli, Cosgafa, Hechanova
Hosted URL: https://nasing.pythonanywhere.com

---

**1. Hashing algorithm used**
- Algorithm: PBKDF2-HMAC-SHA256
- Parameters used in this project:
	- Hash function: SHA-256
	- Iterations: 310,000
	- Derived key stored as hex string
- Rationale: PBKDF2 is a widely supported key-derivation function that intentionally slows hashing to increase cost for brute-force attacks. Using HMAC-SHA256 provides a secure PRF and an iteration count of 310,000 increases computational work required per guess.

**2. How salt works**
- A salt is a per-user random value appended or combined with the password before hashing.
- In this system, the salt is generated using Python's CSPRNG via `secrets.token_hex(32)` (32 bytes → 64 hex chars).
- Purpose:
	- Prevents identical passwords from producing the same hash across users.
	- Stops the use of precomputed rainbow tables because each password requires a unique table keyed by salt.
- Storage: Salt is stored in the database alongside the username and password hash. (This is safe — salts are not secrets.)

**3. How pepper works**
- A pepper is a server-side secret (not stored in the database) that is mixed with the password before hashing.
- This project reads the pepper from an environment variable (`PEPPER`) on the server. The pepper is never written to the database or the repo.
- Purpose:
	- Adds an extra secret only the server knows; an attacker who obtains the DB still lacks the pepper, making offline cracking harder.
	- If a pepper rotates, all new registrations use the new pepper while existing accounts continue to validate using the stored salt + password (pepper rotation requires re-hash on password change or additional migration steps).

**4. How the password meter validates password strength**
- The password meter checks five rules in real time on the client side and mirrors checks on the server:
	1. Lowercase letter: at least one `a–z`
	2. Uppercase letter: at least one `A–Z`
	3. Digit: at least one `0–9`
	4. Symbol: at least one special character (e.g., `!@#$%^&*()`)
	5. Minimum length: at least 12 characters
- Strength determination:
	- `Strong`: all five rules met
	- `Medium`: at least three rules met
	- `Weak`: fewer than three rules met
- Behavior:
	- The client-side meter provides immediate feedback and a visual segmented bar.
	- The server performs the same validation on registration to avoid client-side circumvention.

**5. Why strong passwords are important in cybersecurity**
- Strong passwords substantially increase the time and compute resources required for brute-force and dictionary attacks.
- Combined with salt and pepper, strong passwords reduce risk from:
	- Credential stuffing (reused passwords across sites)
	- Offline cracking if the DB is leaked
	- Automated guessing attacks
- Minimum length and character set complexity exponentially increase the entropy of a password, making attacks infeasible for ordinary adversaries.

**6. Screenshots to include**
Place the following screenshots in the `screenshots/` folder and reference them in the final PDF:
- `screenshots/registration_form.png` — registration form with fields visible
- `screenshots/password_meter.png` — password meter showing each rule
- `screenshots/successful_registration.png` — visible success message after register
- `screenshots/successful_login.png` — dashboard or post-login view
- `screenshots/failed_login.png` — example of failed login with error flash
- `screenshots/db_viewer.png` — database table view showing `username`, `password_hash`, `salt` (ensure `pepper` is NOT present)
- `screenshots/hosted_homepage.png` — the public homepage at the hosted URL

**7. Public URL**
- Hosted site: https://nasing.pythonanywhere.com
- Include this URL in the PDF and provide a screenshot of the homepage.

---

**Appendix: Commands & Notes**
- Create DB (on server):
```bash
python -c "from app import init_db; init_db(); print('DB created')"
```
- Generate secure secrets locally or on server (example):
```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```
- Recommended workflow for final submission:
  1. Take required screenshots and save them to `screenshots/`.
  2. Copy this `documentation.md` into `documentation.pdf` via a PDF printer or use `pandoc`:
	  ```bash
	  pandoc documentation.md -o documentation.pdf
	  ```
  3. Create `hosted_link.txt` containing the public URL.
  4. Create final folder structure `Final_Project_LastName/` with `screenshots/`, `source_code/`, `database/` (optional copy), `documentation.pdf`, `hosted_link.txt`.

**Contact / Notes**
- Pepper and SECRET_KEY must not be committed to the repository. Use environment variables on the hosting server.
- If you want, I can assemble the screenshot filenames and produce a zipped final folder for download. Tell me when your screenshots are ready.

---

End of documentation (concise — fits within 1–3 pages when converted to PDF).
# Cybersecurity Final Project Documentation

**Project Title:** Secure Registration and Login System
**Group Members:** Napuli, Cosgafa, Hechanova
**Date:** June 3, 2026

---

## 1. Hashing Algorithm Used

Our authentication system utilizes the **PBKDF2-HMAC-SHA256** hashing algorithm. PBKDF2 (Password-Based Key Derivation Function 2) is highly secure and recommended by NIST (National Institute of Standards and Technology). 

By using **310,000 iterations**, the hashing process is intentionally made computationally expensive. This delay is unnoticeable to a user logging in (taking a fraction of a second) but makes it incredibly slow and expensive for an attacker attempting to brute-force or dictionary attack the password hashes if the database were compromised.

## 2. How Salt Works

A **Salt** is a random sequence of data added to a password before it is hashed. In our system, every user receives a cryptographically secure, unique 256-bit random salt (generated using Python's `secrets.token_hex(32)`) upon registration. 

This salt is stored in the database alongside the hash. The primary purpose of the salt is to prevent **Rainbow Table attacks** (where attackers use massive, pre-computed tables of hashed passwords). Because every user has a unique salt, even if two users choose the exact same password, their resulting hashes in the database will be completely different.

## 3. How Pepper Works

A **Pepper** is an additional secret value added to the password before hashing, similar to a salt. However, unlike a salt, the pepper is **never stored in the database**. Instead, it lives entirely on the server within the application source code (`app.py`) or as an environment variable.

In our code, we use a complex server-side pepper string. We combine it in the format: `pepper + password + salt`. The key advantage of a pepper is that if an attacker manages to steal the database (which contains the hashes and salts), they still cannot crack the passwords because they do not have the pepper. They would need to compromise both the database *and* the application server to attempt cracking.

## 4. Password Meter & Validation

To ensure users create robust passwords, our system implements a strict, real-time password strength meter that enforces the following five rules:
1. At least one **lowercase** letter (`[a-z]`)
2. At least one **uppercase** letter (`[A-Z]`)
3. At least one **digit** (`[0-9]`)
4. At least one **special symbol** (e.g., `!@#$%^&*()`)
5. A minimum length of **12 characters**

As the user types, JavaScript (`password_meter.js`) evaluates the password against these rules and provides instant visual feedback via a color-coded strength bar and a checklist. Furthermore, the backend `app.py` independently verifies these rules upon form submission. The system rejects the registration unless the password scores high enough to be classified as "Strong" or "Medium" (meeting at least 3 of the 5 criteria).

## 5. The Importance of Strong Passwords in Cybersecurity

Strong passwords act as the first line of defense against unauthorized access to systems and sensitive data. With the vast computing power available today, weak passwords (such as "password123" or names and birthdates) can be cracked in milliseconds. 

By enforcing strong passwords (minimum length, complexity, and unpredictability), we exponentially increase the "keyspace"—the total number of possible password combinations. This makes brute-force attacks mathematically infeasible. Combined with our secure PBKDF2 hashing, salt, and pepper implementation, a strong password ensures that even in the worst-case scenario of a database breach, the user's credentials remain protected.

---

## 6. Screenshots of the Hosted System

*(Please insert your screenshots here before converting to PDF)*
- Registration form showing the Password Meter
- Successful registration
- Successful login
- Failed login attempt
- Database Table showing Username, Password Hash, and Salt (proving the Pepper is absent)

---

## 7. Public URL / Hosted Link

*(Please insert your public URL here)*
**URL:** `[Your PythonAnywhere or Render URL here]`

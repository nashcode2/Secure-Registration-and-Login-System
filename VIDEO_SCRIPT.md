# Video Presentation Script
## Secure Registration and Login System
### Duration: 5-10 minutes

---

## 1. INTRODUCTION (0:00 - 0:30)

Hello! My name is [**YOUR NAME**], and I am part of a group with [**GROUP MEMBER NAMES**].

Today, I will show you our project called the **Secure Registration and Login System**.

The main goal of this project is to show how to safely store user passwords so that hackers cannot easily steal them.

---

## 2. PROJECT OVERVIEW (0:30 - 1:30)

**What is this project?**

This is a website where users can:
- Create a new account (Register)
- Log in with their username and password
- See a dashboard after successful login

**Technologies we used:**

- **Programming Language**: Python with Flask (a simple web framework)
- **Database**: SQLite (a lightweight database)
- **Security Method**: PBKDF2-HMAC-SHA256 password hashing with Salt and Pepper
- **Hosting**: [**PythonAnywhere or Render**] (free web hosting service)

**Why is security important?**

Because we need to protect users' passwords. We never save passwords as plain text. Instead, we use special techniques to scramble them.

---

## 3. REGISTRATION MODULE DEMO (1:30 - 3:00)

*[Screen Share: Navigate to the Registration Page]*

**Step 1: Show the Registration Form**

"Here is the registration form. Users need to enter:
- A username
- A password

As soon as you type in the password field, you will see a Password Strength Meter appear."

*[Type in the password field]*

---

## 4. PASSWORD STRENGTH METER (2:00 - 2:45)

**What is the Password Strength Meter?**

The Password Strength Meter checks if your password is strong and safe to use.

**It checks for 5 things:**

1. **Minimum 12 characters**: Your password must have at least 12 letters, numbers, or symbols.
   
2. **Uppercase letters**: At least one capital letter (like A, B, C).

3. **Lowercase letters**: At least one small letter (like a, b, c).

4. **Numbers**: At least one number (like 1, 2, 3, 0-9).

5. **Special characters**: At least one special symbol (like !, @, #, $, %, &).

*[Demonstrate typing different passwords to show the meter changing]*

**Example of a WEAK password:** "pass123"
- Missing uppercase letters ✗
- Missing special characters ✗
- Only 7 characters ✗

**Example of a STRONG password:** "MyPass@2024!Secure"
- Has uppercase letters ✓
- Has lowercase letters ✓
- Has numbers ✓
- Has special characters ✓
- Has more than 12 characters ✓

*[Show the meter turning green for a strong password]*

---

## 5. PASSWORD HASHING, SALT, AND PEPPER (2:45 - 4:30)

*[Show slides or explain while screen sharing]*

**What is Password Hashing?**

Hashing is like putting your password through a special machine that scrambles it.

- You put in: "MyPass@2024!Secure"
- Machine outputs: "a7f3b9e2c5d8f1a4b6c9e2f5a8b1d4e7f9..."

**Important: This machine works only ONE WAY!**
- You can turn a password into a hash.
- You CANNOT turn a hash back into a password.

**What is a SALT?**

A salt is a random string of characters added to each password BEFORE hashing.

- Each user gets their own unique salt.
- It prevents hackers from using rainbow tables (pre-made lists of hashes).

**Example:**
- Password: "MyPass@2024!Secure"
- Salt (random): "x7k2m9p1"
- Combined: "MyPass@2024!Securex7k2m9p1"
- Then HASH this combined string

**What is a PEPPER?**

A pepper is like a salt, BUT:
- It is NOT stored in the database.
- It stays secret on the server (in code or environment variables).
- Hackers cannot find it even if they steal the database.

**Example:**
- Password: "MyPass@2024!Secure"
- Salt (random, in database): "x7k2m9p1"
- Pepper (secret on server): "super-secret-key"
- Combined: "MyPass@2024!Securex7k2m9p1super-secret-key"
- Then HASH this combined string

---

## 6. DATABASE DEMONSTRATION (3:30 - 4:30)

*[Screen Share: Show the Database Viewer or use a tool like DB Browser]*

"Let me show you how passwords are stored in our database."

*[Open the users table]*

**What you see in the database:**

| Username | Password Hash | Salt |
|----------|---------------|------|
| john_doe | a7f3b9e2c5d8f1a4b6... | x7k2m9p1... |
| jane_smith | f9e2c5d8f1a4b6c9e2... | m1p9k2x7... |

**Important:** 
- You see the username ✓
- You see the password HASH (scrambled) ✓
- You see the SALT ✓
- You DO NOT see the real password ✗
- You DO NOT see the pepper ✗

**Why is this secure?**

Even if a hacker steals this database, they get:
- Scrambled hashes (cannot un-scramble them)
- Salts (but each one is unique, so rainbow tables don't work)
- NO pepper (it's secret on the server)

So the hacker cannot log in as a user or find out real passwords.

---

## 7. LOGIN MODULE DEMO (4:30 - 6:30)

*[Screen Share: Navigate to the Login Page]*

### SCENARIO 1: SUCCESSFUL LOGIN

"Let me show you a successful login with correct credentials."

- Username: john_doe
- Password: MyPass@2024!Secure

*[Click Login button]*

**What happens behind the scenes:**

1. User enters username and password.
2. System takes the password "MyPass@2024!Secure".
3. System finds the salt for john_doe in the database (x7k2m9p1).
4. System adds the pepper (super-secret-key).
5. System HASHES: "MyPass@2024!Securex7k2m9p1super-secret-key"
6. This hash is compared to the stored hash in the database.
7. **If they match → LOGIN SUCCESS!** ✓

*[Show the dashboard page]*

"Great! The user is now logged in and can see the dashboard."

---

### SCENARIO 2: FAILED LOGIN

"Now let me show what happens with the wrong password."

- Username: john_doe
- Password: WrongPassword123

*[Click Login button]*

**What happens:**

1. User enters username and wrong password.
2. System takes "WrongPassword123".
3. System adds the salt and pepper and HASHES it.
4. This hash is compared to the stored hash.
5. **They do NOT match → LOGIN FAILS!** ✗

*[Show error message]*

"You see the error message: 'Incorrect username or password.' The system does not tell the hacker if it was the username or password that was wrong. This is good security practice."

---

## 8. ONLINE HOSTING DEMONSTRATION (6:30 - 7:30)

"Our project is deployed online and accessible to everyone!"

*[Open a web browser]*

"Let me navigate to our hosted website."

*[Type the URL]*

**Hosting Platform:** [**PythonAnywhere** or **Render** or **Heroku**]

*[Show the website loading]*

"Here is our registration page, hosted online."

*[Perform a quick registration or login on the live website]*

"The website works exactly the same as the local version, but now it is available on the internet 24/7."

**Why use free hosting?**

- **Cost**: Free services like PythonAnywhere, Render, or Heroku have free tiers for learning.
- **Easy deployment**: Simple to upload and host Python Flask apps.
- **Real-world practice**: You learn how to deploy to production.

---

## 9. SECURITY BENEFITS DISCUSSION (7:30 - 8:45)

"Let me explain why our security approach is much better than storing plain passwords."

### BENEFIT 1: HASHING
- **What it does**: Scrambles passwords into unreadable code.
- **Why it helps**: Hackers see junk data, not real passwords.

### BENEFIT 2: SALT
- **What it does**: Adds a unique random string to each password.
- **Why it helps**: Prevents rainbow table attacks. Each user has a different hash, even if they use the same password.

### BENEFIT 3: PEPPER
- **What it does**: Adds a server-side secret that is NOT stored in the database.
- **Why it helps**: If database is stolen, hashes are still secure without the pepper.

### BENEFIT 4: STRONG PASSWORD POLICY
- **What it does**: Forces users to create strong passwords (12+ characters, numbers, symbols, uppercase, lowercase).
- **Why it helps**: Weak passwords are easy to crack with brute force attacks. Strong passwords are much harder to guess.

### COMPARISON:

**❌ BAD WAY (Plain Text):**
```
Database stolen:
Username | Password
john_doe | MyPass@2024!Secure  ← HACKER SEES REAL PASSWORD!
```

**✓ GOOD WAY (Our System):**
```
Database stolen:
Username | Password Hash | Salt
john_doe | a7f3b9e2c5d8... | x7k2m9p1...  ← HACKER SEES NOTHING USEFUL!
```

---

## 10. CONCLUSION (8:45 - 10:00)

**Summary:**

Our Secure Registration and Login System shows how to protect user passwords properly:

1. We collect user information (username and password).
2. We check password strength to ensure it is hard to guess.
3. We hash passwords with a unique salt for each user.
4. We add a pepper secret to the server.
5. We store only the hash, salt, and username (never the password).
6. When users log in, we verify by hashing their input and comparing it.
7. The project is hosted online for real-world accessibility.

**Challenges We Faced:**

- [**Mention 1-2 challenges**: e.g., "Understanding how hashing works," "Setting up the database correctly," "Deploying to online hosting"]

**Lessons Learned:**

- Security is important and must be thought about from the start.
- Password security requires multiple layers (hashing, salt, pepper, strong policies).
- Real-world applications must be deployed online, not just run locally.
- User experience and security must balance (password rules must be reasonable).

**Final Thought:**

In the real world, passwords are one of the most important security defenses. By using strong hashing, salts, and peppers, we can protect user data and prevent unauthorized access.

Thank you for watching!

---

## TIPS FOR RECORDING THE VIDEO:

✓ **Speak clearly** - Use simple, easy-to-understand words.
✓ **Go slow** - Don't rush through the content.
✓ **Show examples** - Actually demonstrate on the screen, don't just talk about it.
✓ **Face camera** - Show your face during introduction and conclusion.
✓ **Screen recording** - Use a screen recorder to show the website and code.
✓ **Good lighting** - Make sure your face is clearly visible.
✓ **Good audio** - Use a microphone and test sound quality.
✓ **Practice first** - Run through the script once before recording to check timing.
✓ **Total time**: 5-10 minutes (aim for 7-8 minutes for good coverage).

---

## FILES YOU WILL NEED TO REFERENCE:

- Hosted website URL: [**Check hosted_link.txt**]
- Database file: `source_code/users.db`
- Registration page: `source_code/templates/register.html`
- Login page: `source_code/templates/login.html`
- Password meter code: `source_code/static/js/password_meter.js`

Good luck with your presentation!

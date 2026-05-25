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

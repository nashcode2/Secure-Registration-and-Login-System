/**
 * password_meter.js — Real-Time Password Strength Meter
 * ======================================================
 * Listens to keystrokes on the password input and:
 *   1. Checks 5 complexity rules individually
 *   2. Updates a segmented colour-coded strength bar (Weak / Medium / Strong)
 *   3. Shows a live checklist of which rules are met (✔) or unmet (✘)
 *   4. Shows a real-time confirm-password match indicator
 *
 * This script has NO external dependencies — pure Vanilla JS.
 * It runs entirely in the browser and does NOT send data to the server.
 */

/* ------------------------------------------------------------------ */
/*  Rule Definitions                                                    */
/* ------------------------------------------------------------------ */

/**
 * PASSWORD_RULES — array of rule objects.
 * Each rule has:
 *   id      : matches the data-rule attribute on the DOM <li> element
 *   label   : human-readable description shown in the checklist
 *   test(pw): function that returns true when the rule is satisfied
 */
const PASSWORD_RULES = [
    {
        id: 'lowercase',
        label: 'At least one lowercase letter',
        test: (pw) => /[a-z]/.test(pw)          // rule 1
    },
    {
        id: 'uppercase',
        label: 'At least one uppercase letter',
        test: (pw) => /[A-Z]/.test(pw)          // rule 2
    },
    {
        id: 'digit',
        label: 'At least one digit (0–9)',
        test: (pw) => /[0-9]/.test(pw)          // rule 3
    },
    {
        id: 'special',
        label: 'At least one special character',
        test: (pw) => /[!@#$%^&*()\-_=+\[\]{}|;:'",.<>?/\\`~]/.test(pw)  // rule 4
    },
    {
        id: 'length',
        label: 'Minimum 12 characters',
        test: (pw) => pw.length >= 12           // rule 5
    }
];

/* ------------------------------------------------------------------ */
/*  Strength Calculation                                                */
/* ------------------------------------------------------------------ */

/**
 * evaluateStrength(password)
 * Returns an object: { rulesMet: number[], level: 'weak'|'medium'|'strong' }
 *
 * Strength levels (mirrors server-side check_password_strength):
 *   All 5 rules passed  → strong
 *   3–4 rules passed    → medium
 *   0–2 rules passed    → weak
 *
 * @param {string} password - The current value of the password input.
 * @returns {{ rulesMet: boolean[], level: string }}
 */
function evaluateStrength(password) {
    const rulesMet = PASSWORD_RULES.map(rule => rule.test(password));
    const passCount = rulesMet.filter(Boolean).length;

    let level;
    if (passCount === 5) {
        level = 'strong';
    } else if (passCount >= 3) {
        level = 'medium';
    } else {
        level = 'weak';
    }

    return { rulesMet, level };
}

/* ------------------------------------------------------------------ */
/*  DOM Update Helpers                                                  */
/* ------------------------------------------------------------------ */

/**
 * updateStrengthBar(level)
 * Colours the 3 bar segments based on the current strength level.
 *
 * Segment mapping:
 *   weak   → segment 1 lit red,     2 & 3 grey
 *   medium → segments 1–2 lit yellow, 3 grey
 *   strong → all 3 segments lit green
 *
 * @param {string} level - 'weak', 'medium', or 'strong'
 */
function updateStrengthBar(level) {
    // Collect all three <div class="strength-seg"> elements
    const segs = document.querySelectorAll('.strength-seg');
    if (!segs.length) return;

    // Reset every segment to its default (inactive) state
    segs.forEach(seg => {
        seg.classList.remove('active-weak', 'active-medium', 'active-strong');
    });

    // Light up the appropriate number of segments
    const activeClass = `active-${level}`;
    const counts = { weak: 1, medium: 2, strong: 3 };
    const active = counts[level] || 0;

    for (let i = 0; i < active; i++) {
        segs[i].classList.add(activeClass);
    }
}

/**
 * updateStrengthLabel(level)
 * Sets the text and CSS class on the strength label element.
 *
 * @param {string} level - 'weak', 'medium', or 'strong'
 */
function updateStrengthLabel(level) {
    const labelEl = document.querySelector('.strength-text');
    if (!labelEl) return;

    const labels = {
        '': '',          // empty password → no label
        weak: '⚠ Weak',
        medium: '◈ Medium',
        strong: '✔ Strong'
    };

    labelEl.textContent = labels[level] || '';
    // Remove previous state classes and apply the new one
    labelEl.classList.remove('weak', 'medium', 'strong');
    if (level) labelEl.classList.add(level);
}

/**
 * updateRuleChecklist(rulesMet)
 * Iterates over each rule's <li> element and toggles the met/unmet class
 * plus updates the icon character (✔ or ✘).
 *
 * @param {boolean[]} rulesMet - Array of pass/fail for each rule, same order as PASSWORD_RULES
 */
function updateRuleChecklist(rulesMet) {
    PASSWORD_RULES.forEach((rule, index) => {
        // Each <li> has data-rule="<rule.id>"
        const li = document.querySelector(`.rule-item[data-rule="${rule.id}"]`);
        if (!li) return;

        const iconEl = li.querySelector('.rule-icon');
        const passed = rulesMet[index];

        if (passed) {
            li.classList.add('met');
            li.classList.remove('unmet');
            if (iconEl) iconEl.textContent = '✔';
        } else {
            li.classList.add('unmet');
            li.classList.remove('met');
            if (iconEl) iconEl.textContent = '✘';
        }
    });
}

/* ------------------------------------------------------------------ */
/*  Confirm Password Match Indicator                                    */
/* ------------------------------------------------------------------ */

/**
 * updateMatchIndicator()
 * Reads both the password and confirm-password fields and updates
 * the small indicator element below the confirm field.
 */
function updateMatchIndicator() {
    const pwInput = document.getElementById('password');
    const confirmInput = document.getElementById('confirm_password');
    const indicator = document.getElementById('match-indicator');

    // These elements only exist on register.html — guard gracefully
    if (!pwInput || !confirmInput || !indicator) return;

    const pw = pwInput.value;
    const confirm = confirmInput.value;

    if (confirm === '') {
        // User hasn't typed yet — show nothing
        indicator.textContent = '';
        indicator.className = 'match-indicator';
        return;
    }

    if (pw === confirm) {
        indicator.textContent = '✔ Passwords match';
        indicator.className = 'match-indicator match';
    } else {
        indicator.textContent = '✘ Passwords do not match';
        indicator.className = 'match-indicator no-match';
    }
}

/* ------------------------------------------------------------------ */
/*  Main Event-Listener Setup                                           */
/* ------------------------------------------------------------------ */

/**
 * initPasswordMeter()
 * Called once the DOM is ready. Attaches all event listeners.
 *
 * It handles:
 *   - 'input' on #password → re-evaluate strength + rules + match check
 *   - 'input' on #confirm_password → re-check match only
 */
function initPasswordMeter() {
    const passwordInput = document.getElementById('password');
    if (!passwordInput) return;  // Not on a page with this field — exit silently

    /**
     * handlePasswordInput — runs every time the user types in the password field.
     * Orchestrates all three UI updates in sequence.
     */
    function handlePasswordInput() {
        const password = passwordInput.value;

        if (password === '') {
            // Reset everything to blank / inactive state
            updateStrengthBar('');
            updateStrengthLabel('');
            updateRuleChecklist(PASSWORD_RULES.map(() => false));
            updateMatchIndicator();
            return;
        }

        // 1. Evaluate rules and strength level
        const { rulesMet, level } = evaluateStrength(password);

        // 2. Update the three segmented bar
        updateStrengthBar(level);

        // 3. Update the text label next to the bar
        updateStrengthLabel(level);

        // 4. Update the rule checklist items
        updateRuleChecklist(rulesMet);

        // 5. Re-check match if confirm field has content
        updateMatchIndicator();
    }

    // Attach the main password listener
    passwordInput.addEventListener('input', handlePasswordInput);

    // Also re-check the match indicator whenever confirm changes
    const confirmInput = document.getElementById('confirm_password');
    if (confirmInput) {
        confirmInput.addEventListener('input', updateMatchIndicator);
    }

    // Run once on page load in case the browser pre-fills the field
    handlePasswordInput();
}

/* ------------------------------------------------------------------ */
/*  Bootstrap — run after the DOM is fully parsed                       */
/* ------------------------------------------------------------------ */
document.addEventListener('DOMContentLoaded', initPasswordMeter);

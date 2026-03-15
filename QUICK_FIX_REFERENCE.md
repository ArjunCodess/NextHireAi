# Google OAuth Fix - Quick Reference Card

## The Problem
```
❌ First login: "Invalid state parameter. Please try again."
✅ Second login: Works fine
```

## The Fix (3 Critical Changes)

### 1. app.py - Line ~30
```python
# OLD
app.config['SESSION_PERMANENT'] = False

# NEW
app.config['SESSION_PERMANENT'] = True  # ← CRITICAL: Persist across redirects
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'  # ← NEW: Allow OAuth redirects
```

### 2. routes/auth_routes.py - google_login() function
```python
# OLD
session['oauth_state'] = state

# NEW
session.modified = True  # ← CRITICAL: Force session save
session['oauth_state'] = state
```

### 3. templates/auth/login.html & register.html - Google button handler
```javascript
// OLD
googleBtn.addEventListener('click', function() {
    window.location.href = config.login_url + '?source=login';
});

// NEW
let isRedirecting = false;  // ← NEW: Prevent double clicks
googleBtn.addEventListener('click', function(e) {
    if (isRedirecting) return;  // ← NEW: Block multiple clicks
    isRedirecting = true;
    this.disabled = true;  // ← NEW: Disable button
    window.location.href = config.login_url + '?source=login';
});
```

## Why It Works

| Issue | Cause | Fix |
|-------|-------|-----|
| State not found in session | Non-permanent sessions don't persist | `SESSION_PERMANENT = True` |
| Session not saved before redirect | Flask doesn't auto-save | `session.modified = True` |
| Multiple OAuth flows triggered | No double-click prevention | Disable button after click |

## Test It

```bash
# 1. Clear old sessions
rm -rf flask_session/*

# 2. Restart Flask
python app.py

# 3. Test OAuth
# Go to http://localhost:5000/auth/login
# Click "Continue with Google"
# Should work on FIRST attempt ✅
```

## Debug Output (if it works)

```
[DEBUG] Callback state: abc123xyz...
[DEBUG] Session state: abc123xyz...  ← Should match!
[DEBUG] Session keys: ['oauth_state', 'oauth_source']
```

## Production Deployment

```python
# .env
SECRET_KEY=<use-secrets.token_urlsafe(32)>

# app.py
app.config['SESSION_COOKIE_SECURE'] = True  # HTTPS only

# routes/auth_routes.py
redirect_uri = 'https://yourdomain.com/auth/google/callback'

# Remove debug prints
# print(f"[DEBUG] ...")  ← Delete these
```

## Common Mistakes

❌ Forgetting `session.modified = True`
❌ Using `SESSION_PERMANENT = False`
❌ Not clearing old sessions after config change
❌ Multiple Flask instances running (different session stores)
❌ Not disabling Google button after click

## Success Checklist

- ✅ `SESSION_PERMANENT = True` in app.py
- ✅ `session.modified = True` before redirect
- ✅ `SESSION_COOKIE_SAMESITE = 'Lax'` in app.py
- ✅ Double-click prevention on Google button
- ✅ Old sessions cleared
- ✅ Only one Flask instance running
- ✅ Debug output shows matching states

## Need Help?

1. Check `GOOGLE_OAUTH_FIX.md` for detailed explanation
2. Run `python test_session.py` to verify session persistence
3. Check Flask console for debug output
4. Verify Google Cloud Console redirect URIs match code

## One-Liner Summary

**The session wasn't persisting before the redirect to Google. Fixed by making sessions permanent and forcing Flask to save them.**

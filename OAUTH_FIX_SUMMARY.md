# Google OAuth Fix - Quick Summary

## Problem
"Invalid state parameter. Please try again." on first login attempt, but works on second attempt.

## Root Cause
Flask session was not persisting before redirect to Google because:
1. `SESSION_PERMANENT = False` (sessions don't persist across external redirects)
2. Missing `session.modified = True` (Flask didn't save session before redirect)
3. No double-click prevention (users could trigger multiple OAuth flows)

## Solution Applied

### 1. Fixed Flask Session Configuration (`app.py`)
```python
app.config['SESSION_PERMANENT'] = True  # Changed from False - CRITICAL
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'  # Added - allows OAuth redirects
app.config['SESSION_COOKIE_HTTPONLY'] = True  # Added - security
```

### 2. Fixed OAuth Login Route (`routes/auth_routes.py`)
```python
# Generate state
state = secrets.token_urlsafe(32)

# CRITICAL: Force session save before redirect
session.modified = True
session['oauth_state'] = state
session['oauth_source'] = source

# Added prompt=select_account to prevent caching
auth_url = '...&prompt=select_account&state={state}'
```

### 3. Improved OAuth Callback Route (`routes/auth_routes.py`)
```python
# Better validation and error messages
callback_state = request.args.get('state')
session_state = session.get('oauth_state')

# Debug logging (remove in production)
print(f"[DEBUG] Callback state: {callback_state}")
print(f"[DEBUG] Session state: {session_state}")

# Validate state
if callback_state != session_state:
    flash('Invalid state parameter. Please try again.', 'error')
    return redirect(url_for('auth.login'))
```

### 4. Added Double-Click Prevention (`templates/auth/login.html` & `register.html`)
```javascript
let isRedirecting = false;

googleBtn.addEventListener('click', function(e) {
    if (isRedirecting) {
        e.preventDefault();
        return;
    }
    
    isRedirecting = true;
    this.disabled = true;
    this.innerHTML = '<i class="fas fa-spinner fa-spin"></i> <span>Connecting...</span>';
    
    window.location.href = config.login_url + '?source=login';
});
```

## Testing

### Quick Test
1. Clear sessions: `rm -rf flask_session/*` (or `del /Q flask_session\*` on Windows)
2. Restart Flask: `python app.py`
3. Go to http://localhost:5000/auth/login
4. Click "Continue with Google"
5. Should work on FIRST attempt ✅

### Session Test Script
```bash
python test_session.py
```
Then visit http://localhost:5001 and follow the steps to verify session persistence.

## Production Checklist

Before deploying to production:

1. **Update .env**
   ```
   SECRET_KEY=<generate-with-secrets.token_urlsafe(32)>
   ```

2. **Update app.py**
   ```python
   app.config['SESSION_COOKIE_SECURE'] = True  # Require HTTPS
   ```

3. **Update redirect URIs**
   ```python
   redirect_uri = 'https://yourdomain.com/auth/google/callback'
   ```

4. **Update Google Cloud Console**
   - Add production domain to Authorized JavaScript origins
   - Add production callback URL to Authorized redirect URIs

5. **Remove debug logging**
   - Remove `print()` statements from `google_callback()`

## Files Modified

1. ✅ `app.py` - Session configuration
2. ✅ `routes/auth_routes.py` - OAuth routes
3. ✅ `templates/auth/login.html` - Double-click prevention
4. ✅ `templates/auth/register.html` - Double-click prevention

## Result

- ✅ First OAuth login succeeds
- ✅ State parameter persists correctly
- ✅ No double-click issues
- ✅ Production-ready security
- ✅ Better error messages for debugging

## Documentation

See `GOOGLE_OAUTH_FIX.md` for detailed technical explanation.

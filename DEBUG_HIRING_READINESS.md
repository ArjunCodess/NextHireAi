# Debugging Hiring Readiness Modal Issue

## Problem
The modal "How is my Current Score calculated?" shows static data and doesn't update when role or CV changes.

## Debug Steps Added

### 1. Console Logging
The following logs are now active:

- **When role changes**: Look for `🔄 UPDATE MARKET DATA TRIGGERED`
- **When API is called**: Look for `🔄 === UPDATING HIRING READINESS ===`
- **When data is stored**: Look for `💾 STORED HIRING READINESS DATA`
- **When modal opens**: Look for `🔓 Opening Hiring Readiness Modal`
- **When modal updates**: Look for `📊 === UPDATING MODAL CALCULATION ===`

### 2. Debug Function
Call from browser console:
```javascript
window.debugHiringReadiness()
```

This will show:
- Current selected role
- Stored hiring readiness data
- Whether data is available
- Breakdown scores
- Modal state

### 3. Visual Indicators
- Modal header now shows: "For [Role] (Updated: [Time])"
- This proves which role's data is being displayed

## How to Test

### Test 1: Check if API is called
1. Open browser DevTools → Console
2. Select a role from dropdown
3. Look for these logs in order:
   ```
   🔄 UPDATE MARKET DATA TRIGGERED
   🔄 === UPDATING HIRING READINESS ===
   💾 STORED HIRING READINESS DATA
   ```
4. **If you DON'T see these logs** → Role change is not triggering recalculation

### Test 2: Check if data is stored
1. After selecting a role, run in console:
   ```javascript
   window.debugHiringReadiness()
   ```
2. Check the output:
   - Is `Data Available: true`?
   - Does `breakdown` object have values?
   - Does `role` match what you selected?
3. **If data is null or old** → Storage issue

### Test 3: Check if modal uses stored data
1. Select a role (e.g., "Data Scientist")
2. Wait for data to load (check console for `💾 STORED`)
3. Click "How is this calculated?"
4. Look for: `📊 === UPDATING MODAL CALCULATION ===`
5. Check if it says: `✅ Using actual breakdown data`
6. **If it says `⚠️ No hiring readiness data available`** → Modal opening before data is ready

### Test 4: Check Network Tab
1. Open DevTools → Network tab
2. Select a role
3. Look for request to: `/analysis/api/hiring-readiness?role=...`
4. Click on it and check:
   - Status: Should be 200
   - Response: Should have `success: true` and `readiness_data` object
5. **If response has old data** → Backend caching issue
6. **If response has new data but UI doesn't update** → Frontend state issue

## Expected Flow

```
User selects role
    ↓
updateMarketData() called
    ↓
updateHiringReadiness(role) called
    ↓
Fetch /analysis/api/hiring-readiness?role=X
    ↓
Store response in currentHiringReadinessData
    ↓
Update UI elements (Current Readiness, etc.)
    ↓
User clicks "How is this calculated?"
    ↓
openHiringReadinessModal() called
    ↓
Check if data exists
    ↓
updateModalWithRoleData(role) called
    ↓
updateModalCalculationExample() called
    ↓
Modal displays breakdown from currentHiringReadinessData
```

## Common Issues & Solutions

### Issue 1: Modal shows old data
**Symptom**: Modal shows "Data Scientist" data even after selecting "Software Engineer"

**Check**:
```javascript
window.debugHiringReadiness()
// Look at the 'role' field
```

**Solution**: If role is wrong, the API is not being called with new role

### Issue 2: Modal shows hardcoded values (58%, 42%, etc.)
**Symptom**: Scores never change from initial values

**Check**: Look for `⚠️ No hiring readiness data available` in console when modal opens

**Solution**: Data is not being stored or modal is opening before data loads

### Issue 3: API returns same data for different roles
**Symptom**: Network tab shows different role in URL but same response

**Check**: Backend logs (check terminal where Flask is running)

**Solution**: Backend caching or not using role parameter

### Issue 4: Modal updates but main card doesn't (or vice versa)
**Symptom**: Inconsistent data between card and modal

**Check**: Both should use `currentHiringReadinessData`

**Solution**: Ensure both read from same source

## Quick Fixes

### If modal is not updating:
1. Clear browser cache
2. Hard refresh (Ctrl+Shift+R or Cmd+Shift+R)
3. Check if `currentHiringReadinessData` is being set (use debug function)

### If API is not being called:
1. Check if `updateMarketData()` is being triggered
2. Check if role dropdown has `onchange="updateMarketData()"`
3. Verify no JavaScript errors in console

### If data is stale:
1. Check timestamp in debug output
2. Verify API URL includes `&_t=` timestamp parameter (prevents caching)
3. Check backend is not caching responses

## Next Steps

Run the tests above and report:
1. Which logs appear in console
2. What `window.debugHiringReadiness()` returns
3. What Network tab shows for the API call
4. Any JavaScript errors

This will pinpoint exactly where the issue is.

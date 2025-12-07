# 🚨 Firebase Authentication Troubleshooting

## Most Common Issue: "auth/operation-not-allowed"

This means **Email/Password authentication is NOT enabled** in Firebase Console.

### ✅ **Fix This Now (Takes 2 Minutes):**

1. **Go to Firebase Console**
   - Open: https://console.firebase.google.com/
   - Select your project: **finfreedom-5b41c**

2. **Enable Email/Password Authentication**
   - Click "**Build**" → "**Authentication**" in left sidebar
   - Click "**Get started**" (if you haven't already)
   - Click the "**Sign-in method**" tab
   - Find "**Email/Password**" in the list
   - Click on it
   - **Toggle the FIRST switch to ENABLE** (not the second one for "Email link")
   - Click "**Save**"

3. **For Google Sign-In (Optional)**
   - Still in "Sign-in method" tab
   - Find "**Google**" in the list
   - Click on it
   - Toggle "**Enable**"
   - Select your email from dropdown
   - Click "**Save**"

4. **Refresh Your Browser**
   - Go back to http://localhost:3000
   - Try signing up again

---

## 📊 **What Each Error Means:**

| Error | What It Means | Solution |
|-------|---------------|----------|
| `auth/operation-not-allowed` | Email/Password NOT enabled in Firebase | Enable it in Firebase Console (see above) |
| `auth/invalid-credential` | Wrong email or password | Check your typing or create account first |
| `auth/user-not-found` | Account doesn't exist | Use Sign Up instead of Login |
| `auth/email-already-in-use` | Account already exists | Use Login instead of Sign Up |
| `auth/popup-blocked` | Browser blocked Google popup | Allow popups for localhost |
| `auth/invalid-api-key` | Wrong API key in .env.local | Double-check Firebase config |

---

## 🔍 **Check Your Setup:**

### 1. Verify .env.local Values
Your file should have real values (not placeholders):
```env
NEXT_PUBLIC_FIREBASE_API_KEY=AIzaSyBW0Sg77xCVQqsoLx2F_Xnxcmoj6c4D-cg
NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN=finfreedom-5b41c.firebaseapp.com
NEXT_PUBLIC_FIREBASE_PROJECT_ID=finfreedom-5b41c
```
✅ These look correct!

### 2. Check Browser Console
1. Open browser DevTools (F12 or Right-click → Inspect)
2. Go to "Console" tab
3. Look for error messages
4. Share them if you need help

### 3. Test Step-by-Step

**Test Sign Up:**
1. Go to http://localhost:3000/signup
2. Enter: test@example.com
3. Password: test123456
4. Click "Sign Up"
5. What error do you see?

**Test Login (only after Sign Up works):**
1. Go to http://localhost:3000/login
2. Use the SAME email/password you signed up with
3. Click "Sign In"

---

## 🎯 **Quick Checklist**

- [ ] Firebase project created
- [ ] Email/Password authentication **ENABLED** (check Firebase Console!)
- [ ] .env.local has correct values
- [ ] Dev server restarted after .env changes
- [ ] Trying to SIGN UP first (not login)
- [ ] Using valid email format
- [ ] Password is at least 6 characters

---

## 💡 **Most Likely Issue:**

Based on your error, you probably need to:

1. Go to Firebase Console
2. Enable Email/Password authentication
3. Try signing up again

**This is the #1 reason for auth errors!**

---

## 🆘 **Still Not Working?**

Share:
1. The exact error message you see on screen
2. Any error in browser console (F12)
3. Screenshot of Firebase Console → Authentication → Sign-in method tab

I'll help you debug it!

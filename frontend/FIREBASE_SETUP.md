# 🔥 Firebase Setup Guide - REQUIRED FOR AUTHENTICATION

## ⚠️ You're seeing "Please pass a valid API key" error because Firebase isn't configured yet!

## Step-by-Step Firebase Configuration

### 1. Go to Firebase Console
Open: https://console.firebase.google.com/

### 2. Create or Select a Project
- Click "Add project" (or select existing project)
- Name it "FinFreedom" (or any name you prefer)
- Accept terms and click "Create project"

### 3. Enable Authentication
1. In Firebase Console, click "Authentication" in the left sidebar
2. Click "Get started"
3. Enable these sign-in methods:
   - **Email/Password**: Click, toggle "Enable", Save
   - **Google**: Click, toggle "Enable", add support email, Save

### 4. Get Your Firebase Configuration
1. Click the ⚙️ gear icon (Settings) → "Project settings"
2. Scroll down to "Your apps"
3. Click the `</>` (Web) icon
4. Register your app (name it "FinFreedom Web")
5. Copy the `firebaseConfig` object

You'll see something like this:
```javascript
const firebaseConfig = {
  apiKey: "AIzaSyXXXXXXXXXXXXXXXXXXXXXXXX",
  authDomain: "your-project.firebaseapp.com",
  projectId: "your-project-id",
  storageBucket: "your-project.appspot.com",
  messagingSenderId: "123456789012",
  appId: "1:123456789012:web:abcdef123456"
};
```

### 5. Update Your .env.local File

Open: `/Users/shivendhruv/Projects/FinFreedom/frontend/.env.local`

Replace the placeholder values with your actual Firebase config:

```env
# Firebase Configuration - GET FROM FIREBASE CONSOLE
NEXT_PUBLIC_FIREBASE_API_KEY=AIzaSyXXXXXXXXXXXXXXXXXXXXXXXX
NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN=your-project.firebaseapp.com
NEXT_PUBLIC_FIREBASE_PROJECT_ID=your-project-id
NEXT_PUBLIC_FIREBASE_STORAGE_BUCKET=your-project.appspot.com
NEXT_PUBLIC_FIREBASE_MESSAGING_SENDER_ID=123456789012
NEXT_PUBLIC_FIREBASE_APP_ID=1:123456789012:web:abcdef123456

# Backend API URL
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 6. Restart Your Development Server

After updating `.env.local`:
1. Stop the dev server (Ctrl+C or Command+C)
2. Restart it: `npm run dev`
3. Refresh your browser

### 7. Verify It Works
1. Go to http://localhost:3000
2. Click "Sign Up"
3. Enter email and password
4. You should be able to create an account!

---

## 🔒 For Google Sign-In (Optional but Recommended)

### Additional Steps:
1. In Firebase Console → Authentication → Sign-in method → Google
2. Make sure it's enabled
3. Add your support email
4. For production: Add authorized domains

---

## 🚨 Common Issues

### "Invalid API Key" Error
- Double-check you copied the FULL API key (starts with `AIzaSy...`)
- Make sure there are NO quotes around the values in `.env.local`
- Restart the dev server after changes

### "Auth domain not authorized"
- In Firebase Console → Authentication → Settings → Authorized domains
- Add `localhost` if not already there

### Still not working?
1. Clear browser cache
2. Try incognito/private browsing
3. Check browser console for specific error messages

---

## ✅ Quick Checklist

- [ ] Created Firebase project
- [ ] Enabled Email/Password authentication
- [ ] Enabled Google authentication
- [ ] Copied Firebase config
- [ ] Updated `.env.local` with real values
- [ ] Restarted dev server
- [ ] Tested sign-up

---

## 📝 Example .env.local (with fake values)

```env
# DO NOT USE THESE - REPLACE WITH YOUR OWN FROM FIREBASE CONSOLE!
NEXT_PUBLIC_FIREBASE_API_KEY=AIzaSyB1a2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q
NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN=finfreedom-12345.firebaseapp.com
NEXT_PUBLIC_FIREBASE_PROJECT_ID=finfreedom-12345
NEXT_PUBLIC_FIREBASE_STORAGE_BUCKET=finfreedom-12345.appspot.com
NEXT_PUBLIC_FIREBASE_MESSAGING_SENDER_ID=123456789012
NEXT_PUBLIC_FIREBASE_APP_ID=1:123456789012:web:abc123def456ghi789

NEXT_PUBLIC_API_URL=http://localhost:8000
```

---

## 🎯 After Firebase is Working

Once authentication works, you'll want to:
1. Create the Python backend (FastAPI with Yahoo Finance)
2. Connect frontend to backend API
3. Add stock search and recommendations

---

**Need more help?** Check the Firebase documentation: https://firebase.google.com/docs/auth

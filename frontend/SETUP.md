# FinFreedom Frontend

A modern Next.js frontend application for the FinFreedom stock investment platform with Firebase authentication.

## Features

✅ **Authentication System**
- Email/Password authentication
- Google Sign-In
- Protected routes
- Session management

✅ **User Interface**
- Modern, responsive design with Tailwind CSS
- Login and Signup pages
- Protected Dashboard
- Navigation bar with user status

✅ **Tech Stack**
- Next.js 15 with App Router
- React 19
- TypeScript
- Firebase Authentication
- Axios for API calls
- React Icons
- Tailwind CSS

## Setup Instructions

### 1. Install Dependencies

```bash
cd frontend
npm install
```

### 2. Configure Firebase

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Create a new project or use an existing one
3. Enable Authentication (Email/Password and Google providers)
4. Copy your Firebase configuration

### 3. Environment Variables

Update the `.env.local` file with your Firebase credentials:

```env
NEXT_PUBLIC_FIREBASE_API_KEY=your-api-key-here
NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN=your-project.firebaseapp.com
NEXT_PUBLIC_FIREBASE_PROJECT_ID=your-project-id
NEXT_PUBLIC_FIREBASE_STORAGE_BUCKET=your-project.appspot.com
NEXT_PUBLIC_FIREBASE_MESSAGING_SENDER_ID=your-messaging-sender-id
NEXT_PUBLIC_FIREBASE_APP_ID=your-app-id

# Backend API URL (when you have a backend running)
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 4. Run Development Server

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

## Project Structure

```
frontend/
├── src/
│   ├── app/
│   │   ├── layout.tsx          # Root layout with AuthProvider
│   │   ├── page.tsx            # Landing page
│   │   ├── login/
│   │   │   └── page.tsx        # Login page
│   │   ├── signup/
│   │   │   └── page.tsx        # Signup page
│   │   └── dashboard/
│   │       └── page.tsx        # Protected dashboard
│   ├── components/
│   │   ├── Navbar.tsx          # Navigation component
│   │   └── ProtectedRoute.tsx  # Route protection wrapper
│   ├── contexts/
│   │   └── AuthContext.tsx     # Authentication context
│   └── lib/
│       └── firebase.ts         # Firebase configuration
├── .env.local                  # Environment variables
└── package.json
```

## Available Pages

- **`/`** - Landing page with features
- **`/login`** - Login page
- **`/signup`** - Signup page
- **`/dashboard`** - Protected dashboard (requires authentication)

## Authentication Flow

1. User signs up or logs in
2. Firebase handles authentication
3. User token is stored in localStorage
4. Token is sent to backend API (when available)
5. Protected routes check authentication status
6. Unauthenticated users are redirected to login

## Next Steps

### Backend Integration
Once you have your FastAPI backend running:
1. Update `NEXT_PUBLIC_API_URL` in `.env.local`
2. The frontend will automatically send authentication tokens
3. Implement API calls for:
   - Stock search
   - Stock details
   - Recommendations
   - Watchlist management

### Additional Features to Implement
- [ ] Stock search functionality
- [ ] Individual stock detail pages
- [ ] Watchlist management
- [ ] Portfolio tracking
- [ ] Real-time stock data display
- [ ] Recommendation algorithm integration
- [ ] News and sentiment display

## Common Issues

### Firebase Authentication Not Working
- Ensure you've enabled Email/Password and Google providers in Firebase Console
- Check that all environment variables are correctly set
- Verify your domain is added to authorized domains in Firebase

### Build Errors
```bash
# Clear cache and reinstall
rm -rf node_modules .next
npm install
npm run dev
```

## Support

For issues or questions, please open an issue on the GitHub repository.

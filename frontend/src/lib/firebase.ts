import { initializeApp, getApps } from 'firebase/app';
import { getAuth } from 'firebase/auth';
import { getFirestore } from 'firebase/firestore';

// Your Firebase configuration
// TODO: Replace these with your actual Firebase config values
const firebaseConfig = {
  apiKey: "AIzaSyCybr7bFA4d1AhJSFtD6Ha3nSLbyVdWoEE",
  authDomain: "finfreedom-8a6c0.firebaseapp.com",
  projectId: "finfreedom-8a6c0",
  storageBucket: "finfreedom-8a6c0.firebasestorage.app",
  messagingSenderId: "230871844684",
  appId: "1:230871844684:web:eccbf6c3ded91996e2f1e9",
  measurementId: "G-HJ7CPZ3XTL"
};


// Initialize Firebase
const app = getApps().length === 0 ? initializeApp(firebaseConfig) : getApps()[0];
const auth = getAuth(app);
const db = getFirestore(app);

export { app, auth, db };

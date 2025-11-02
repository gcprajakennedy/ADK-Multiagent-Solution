import React, { createContext, useContext, useState, useEffect } from 'react';
import {
  User,
  signInWithPopup,
  GoogleAuthProvider,
  signOut as firebaseSignOut,
  onAuthStateChanged,
} from 'firebase/auth';
import { auth } from '../lib/firebase';
import toast from 'react-hot-toast';

interface AuthContextType {
  user: User | null;
  loading: boolean;
  signInWithGoogle: () => Promise<void>;
  signOut: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
};

// Mock user for when Firebase is not configured
const createMockUser = (): any => ({
  uid: 'mock-user-' + Date.now(),
  email: 'demo@example.com',
  displayName: 'Demo User',
  photoURL: 'https://api.dicebear.com/7.x/avataaars/svg?seed=demo',
  emailVerified: true,
});

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (auth) {
      // Real Firebase authentication
      const unsubscribe = onAuthStateChanged(auth, (user) => {
        setUser(user);
        setLoading(false);
      });
      return unsubscribe;
    } else {
      // Mock authentication mode
      console.log('🎭 Running in mock authentication mode');
      
      // Check if mock user exists in localStorage
      const savedUser = localStorage.getItem('mockUser');
      if (savedUser) {
        setUser(JSON.parse(savedUser));
      }
      setLoading(false);
    }
  }, []);

  const signInWithGoogle = async () => {
    try {
      if (auth) {
        // Real Firebase sign in
        const provider = new GoogleAuthProvider();
        await signInWithPopup(auth, provider);
        toast.success('Signed in successfully!');
      } else {
        // Mock sign in
        const mockUser = createMockUser();
        setUser(mockUser);
        localStorage.setItem('mockUser', JSON.stringify(mockUser));
        toast.success('Signed in successfully! (Mock Mode)');
      }
    } catch (error: any) {
      console.error('Sign in error:', error);
      toast.error(error.message || 'Failed to sign in');
      throw error;
    }
  };

  const signOut = async () => {
    try {
      if (auth) {
        // Real Firebase sign out
        await firebaseSignOut(auth);
      } else {
        // Mock sign out
        setUser(null);
        localStorage.removeItem('mockUser');
      }
      toast.success('Signed out successfully!');
    } catch (error: any) {
      console.error('Sign out error:', error);
      toast.error(error.message || 'Failed to sign out');
      throw error;
    }
  };

  const value = {
    user,
    loading,
    signInWithGoogle,
    signOut,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

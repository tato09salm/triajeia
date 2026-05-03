import React, { useState, useEffect, createContext, useContext } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate, Link, useLocation } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import { HeartPulse } from 'lucide-react';
import { authAPI } from './services/api';

// ── AUTH CONTEXT ──────────────────────────────────────────────────────────────
export const AuthContext = createContext(null);

export function useAuth() {
  return useContext(AuthContext);
}

function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem('access_token');
    if (token) {
      authAPI.me()
        .then(res => setUser(res.data))
        .catch(() => localStorage.removeItem('access_token'))
        .finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, []);

  const login = async (username, password) => {
    const res = await authAPI.login(username, password);
    localStorage.setItem('access_token', res.data.access_token);
    setUser(res.data.user);
    return res.data.user;
  };

  const logout = () => {
    localStorage.removeItem('access_token');
    setUser(null);
  };

  if (loading) {
    return (
      <div style={{ display:'flex', alignItems:'center', justifyContent:'center', height:'100vh', background:'#0a0f1e' }}>
        <div style={{ textAlign:'center', color:'#64b5f6' }}>
          <div style={{ display:'flex', justifyContent:'center', marginBottom:16 }}>
            <HeartPulse size={48} strokeWidth={1.5} color="#00A86B" aria-hidden />
          </div>
          <div style={{ fontFamily:'monospace', letterSpacing:4 }}>CARGANDO SISTEMA...</div>
        </div>
      </div>
    );
  }

  return (
    <AuthContext.Provider value={{ user, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

function PrivateRoute({ children }) {
  const { user } = useAuth();
  return user ? children : <Navigate to="/login" replace />;
}

// ── LAZY IMPORTS ──────────────────────────────────────────────────────────────
const LoginPage = React.lazy(() => import('./pages/LoginPage'));
const DashboardLayout = React.lazy(() => import('./pages/DashboardLayout'));
const OperationalDashboard = React.lazy(() => import('./pages/OperationalDashboard'));
const ManagementDashboard = React.lazy(() => import('./pages/ManagementDashboard'));
const TriagePage = React.lazy(() => import('./pages/TriagePage'));
const PatientsPage = React.lazy(() => import('./pages/PatientsPage'));
const TriageHistoryPage = React.lazy(() => import('./pages/TriageHistoryPage'));
const ReportsPage = React.lazy(() => import('./pages/ReportsPage'));

export default function App() {
  return (
    <AuthProvider>
      <Router>
        <React.Suspense fallback={
          <div style={{ display:'flex', alignItems:'center', justifyContent:'center', height:'100vh', background:'#0a0f1e', color:'#64b5f6' }}>
            <span style={{ fontFamily:'monospace' }}>Cargando módulo...</span>
          </div>
        }>
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/" element={<PrivateRoute><DashboardLayout /></PrivateRoute>}>
              <Route index element={<Navigate to="/operacional" replace />} />
              <Route path="operacional" element={<OperationalDashboard />} />
              <Route path="gestion" element={<ManagementDashboard />} />
              <Route path="triaje" element={<TriagePage />} />
              <Route path="pacientes" element={<PatientsPage />} />
              <Route path="historial" element={<TriageHistoryPage />} />
              <Route path="reportes" element={<ReportsPage />} />
            </Route>
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </React.Suspense>
        <Toaster position="top-right" toastOptions={{
          duration: 4000,
          style: { background: '#1e293b', color: '#e2e8f0', border: '1px solid #334155' }
        }} />
      </Router>
    </AuthProvider>
  );
}

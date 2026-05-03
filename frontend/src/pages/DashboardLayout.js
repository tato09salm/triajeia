import React, { useState } from 'react';
import { Outlet, NavLink, useNavigate } from 'react-router-dom';
import {
  LayoutDashboard,
  TrendingUp,
  Stethoscope,
  Users,
  ClipboardList,
  FileText,
  HeartPulse,
  ChevronLeft,
  ChevronRight,
  LogOut,
} from 'lucide-react';
import { useAuth } from '../App';

const NAV_ITEMS = [
  { path: '/operacional', label: 'Operacional', Icon: LayoutDashboard, desc: 'Dashboard del día' },
  { path: '/gestion', label: 'Gestión', Icon: TrendingUp, desc: 'Métricas históricas' },
  { path: '/triaje', label: 'Nuevo Triaje', Icon: Stethoscope, desc: 'Evaluar paciente' },
  { path: '/pacientes', label: 'Pacientes', Icon: Users, desc: 'Registro clínico' },
  { path: '/historial', label: 'Historial', Icon: ClipboardList, desc: 'Triajes realizados' },
  { path: '/reportes', label: 'Reportes PDF', Icon: FileText, desc: 'Generar reportes' },
];

const URGENCY_COLORS = {
  critico: '#ef4444',
  alto: '#f97316',
  moderado: '#eab308',
  bajo: '#22c55e',
};

export default function DashboardLayout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [collapsed, setCollapsed] = useState(false);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div style={styles.root}>
      {/* SIDEBAR */}
      <aside style={{ ...styles.sidebar, width: collapsed ? 70 : 240 }}>
        {/* Brand */}
        <div style={styles.brand}>
          <span style={styles.brandIcon}>
            <HeartPulse size={28} strokeWidth={2} color="#00A86B" aria-hidden />
          </span>
          {!collapsed && (
            <div>
              <div style={styles.brandName}>TRIAJE IA</div>
              <div style={styles.brandSub}>v1.0.0</div>
            </div>
          )}
        </div>

        {/* System status */}
        {!collapsed && (
          <div style={styles.statusBadge}>
            <span style={styles.statusDot} />
            <span style={styles.statusText}>Sistema Activo</span>
          </div>
        )}

        {/* Navigation */}
        <nav style={styles.nav}>
          {NAV_ITEMS.map(item => (
            <NavLink
              key={item.path}
              to={item.path}
              style={({ isActive }) => ({
                ...styles.navItem,
                ...(isActive ? styles.navItemActive : {}),
              })}
            >
              <span style={styles.navIcon}>
                <item.Icon size={18} strokeWidth={1.75} aria-hidden />
              </span>
              {!collapsed && (
                <div>
                  <div style={styles.navLabel}>{item.label}</div>
                  <div style={styles.navDesc}>{item.desc}</div>
                </div>
              )}
            </NavLink>
          ))}
        </nav>

        {/* Collapse toggle */}
        <button
          style={styles.collapseBtn}
          onClick={() => setCollapsed(!collapsed)}
          title={collapsed ? 'Expandir' : 'Colapsar'}
        >
          {collapsed ? <ChevronRight size={18} aria-hidden /> : <ChevronLeft size={18} aria-hidden />}
        </button>

        {/* User info */}
        <div style={styles.userArea}>
          <div style={styles.userAvatar}>
            {user?.full_name?.charAt(0) || 'U'}
          </div>
          {!collapsed && (
            <div style={{ flex: 1, minWidth: 0 }}>
              <div style={styles.userName}>{user?.full_name}</div>
              <div style={styles.userRole}>{user?.role?.toUpperCase()}</div>
            </div>
          )}
          {!collapsed && (
            <button style={styles.logoutBtn} onClick={handleLogout} title="Cerrar sesión" type="button">
              <LogOut size={18} aria-hidden />
            </button>
          )}
        </div>
      </aside>

      {/* MAIN CONTENT */}
      <main style={styles.main}>
        {/* Top bar */}
        <header style={styles.topbar}>
          <div style={styles.topbarLeft}>
            <div style={styles.clock}>{new Date().toLocaleDateString('es-PE', {
              weekday: 'long', year: 'numeric', month: 'long', day: 'numeric'
            })}</div>
          </div>
          <div style={styles.topbarRight}>
            <div style={styles.urgencyLegend}>
              {Object.entries(URGENCY_COLORS).map(([level, color]) => (
                <div key={level} style={styles.legendItem}>
                  <div style={{ ...styles.legendDot, background: color }} />
                  <span style={styles.legendLabel}>{level.charAt(0).toUpperCase() + level.slice(1)}</span>
                </div>
              ))}
            </div>
          </div>
        </header>

        {/* Page content */}
        <div style={styles.content}>
          <Outlet />
        </div>
      </main>
    </div>
  );
}

const styles = {
  root: {
    display: 'flex',
    minHeight: '100vh',
    background: '#020810',
    fontFamily: "'Inter', 'Segoe UI', sans-serif",
  },
  sidebar: {
    background: 'rgba(8, 15, 35, 0.98)',
    borderRight: '1px solid rgba(0,168,107,0.15)',
    display: 'flex',
    flexDirection: 'column',
    padding: '20px 0',
    position: 'fixed',
    top: 0,
    left: 0,
    bottom: 0,
    zIndex: 100,
    transition: 'width 0.2s ease',
    overflow: 'hidden',
  },
  brand: {
    display: 'flex',
    alignItems: 'center',
    gap: 12,
    padding: '0 20px 20px',
    borderBottom: '1px solid rgba(0,168,107,0.1)',
    marginBottom: 16,
  },
  brandIcon: {
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    filter: 'drop-shadow(0 0 8px rgba(0,168,107,0.5))',
    flexShrink: 0,
  },
  brandName: {
    color: '#f8fafc',
    fontSize: 16,
    fontWeight: 700,
    letterSpacing: 3,
    fontFamily: 'monospace',
  },
  brandSub: {
    color: '#4ade80',
    fontSize: 9,
    letterSpacing: 2,
  },
  statusBadge: {
    display: 'flex',
    alignItems: 'center',
    gap: 8,
    margin: '0 16px 16px',
    padding: '6px 12px',
    background: 'rgba(0,168,107,0.08)',
    borderRadius: 20,
    border: '1px solid rgba(0,168,107,0.2)',
  },
  statusDot: {
    width: 7,
    height: 7,
    borderRadius: '50%',
    background: '#00A86B',
    boxShadow: '0 0 6px rgba(0,168,107,0.8)',
    animation: 'pulse 2s infinite',
  },
  statusText: {
    color: '#4ade80',
    fontSize: 11,
    letterSpacing: 1,
  },
  nav: {
    flex: 1,
    padding: '0 12px',
    display: 'flex',
    flexDirection: 'column',
    gap: 4,
    overflowY: 'auto',
  },
  navItem: {
    display: 'flex',
    alignItems: 'center',
    gap: 12,
    padding: '10px 12px',
    borderRadius: 8,
    textDecoration: 'none',
    color: '#64748b',
    transition: 'all 0.15s',
  },
  navItemActive: {
    background: 'rgba(0,168,107,0.12)',
    color: '#4ade80',
    borderLeft: '3px solid #00A86B',
  },
  navIcon: {
    flexShrink: 0,
    width: 24,
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
  },
  navLabel: {
    fontSize: 13,
    fontWeight: 500,
    lineHeight: 1.2,
  },
  navDesc: {
    fontSize: 10,
    opacity: 0.6,
    marginTop: 2,
  },
  collapseBtn: {
    margin: '12px 16px',
    padding: '8px',
    background: 'rgba(100,116,139,0.1)',
    border: '1px solid rgba(100,116,139,0.2)',
    borderRadius: 6,
    color: '#64748b',
    cursor: 'pointer',
    fontSize: 14,
    fontFamily: 'monospace',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
  },
  userArea: {
    display: 'flex',
    alignItems: 'center',
    gap: 10,
    padding: '16px 16px 0',
    borderTop: '1px solid rgba(100,116,139,0.15)',
    marginTop: 4,
  },
  userAvatar: {
    width: 34,
    height: 34,
    borderRadius: '50%',
    background: 'linear-gradient(135deg, #00A86B, #0ea5e9)',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    color: 'white',
    fontWeight: 700,
    fontSize: 14,
    flexShrink: 0,
  },
  userName: {
    color: '#cbd5e1',
    fontSize: 12,
    fontWeight: 500,
    overflow: 'hidden',
    textOverflow: 'ellipsis',
    whiteSpace: 'nowrap',
  },
  userRole: {
    color: '#00A86B',
    fontSize: 9,
    letterSpacing: 2,
    marginTop: 2,
  },
  logoutBtn: {
    background: 'none',
    border: 'none',
    color: '#475569',
    cursor: 'pointer',
    fontSize: 18,
    padding: 4,
    flexShrink: 0,
  },
  main: {
    flex: 1,
    marginLeft: 240,
    display: 'flex',
    flexDirection: 'column',
    minHeight: '100vh',
    transition: 'margin-left 0.2s ease',
  },
  topbar: {
    background: 'rgba(8, 15, 35, 0.9)',
    borderBottom: '1px solid rgba(0,168,107,0.1)',
    padding: '12px 24px',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'space-between',
    position: 'sticky',
    top: 0,
    zIndex: 50,
    backdropFilter: 'blur(10px)',
  },
  topbarLeft: {},
  clock: {
    color: '#64748b',
    fontSize: 12,
    textTransform: 'capitalize',
  },
  topbarRight: {},
  urgencyLegend: {
    display: 'flex',
    gap: 16,
  },
  legendItem: {
    display: 'flex',
    alignItems: 'center',
    gap: 6,
  },
  legendDot: {
    width: 8,
    height: 8,
    borderRadius: '50%',
  },
  legendLabel: {
    color: '#64748b',
    fontSize: 11,
  },
  content: {
    flex: 1,
    padding: '24px',
    overflowY: 'auto',
  },
};

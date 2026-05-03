import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { HeartPulse, ArrowRight, Loader2 } from 'lucide-react';
import { useAuth } from '../App';
import toast from 'react-hot-toast';

export default function LoginPage() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      await login(username, password);
      toast.success('Bienvenido al sistema');
      navigate('/operacional');
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Credenciales inválidas');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={styles.wrapper}>
      {/* Background grid */}
      <div style={styles.grid} />
      
      {/* Glow orbs */}
      <div style={{...styles.orb, top:'10%', left:'15%', background:'rgba(0,168,107,0.15)'}} />
      <div style={{...styles.orb, bottom:'15%', right:'10%', background:'rgba(15,76,129,0.25)', width:500, height:500}} />

      <div style={styles.card}>
        {/* Logo */}
        <div style={styles.logoArea}>
          <div style={styles.crossIcon}>
            <HeartPulse size={40} strokeWidth={2} color="#00A86B" aria-hidden />
          </div>
          <div>
            <div style={styles.logoTitle}>TRIAJE IA</div>
            <div style={styles.logoSub}>Sistema Clínico Inteligente</div>
          </div>
        </div>

        <div style={styles.divider} />

        <h2 style={styles.heading}>Acceso al Sistema</h2>
        <p style={styles.subheading}>Ingrese sus credenciales institucionales</p>

        <form onSubmit={handleSubmit} style={styles.form}>
          <div style={styles.field}>
            <label style={styles.label}>USUARIO</label>
            <input
              type="text"
              value={username}
              onChange={e => setUsername(e.target.value)}
              placeholder="usuario"
              style={styles.input}
              required
              autoFocus
            />
          </div>

          <div style={styles.field}>
            <label style={styles.label}>CONTRASEÑA</label>
            <input
              type="password"
              value={password}
              onChange={e => setPassword(e.target.value)}
              placeholder="••••••••"
              style={styles.input}
              required
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            style={{
              ...styles.button,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              opacity: loading ? 0.7 : 1,
              cursor: loading ? 'not-allowed' : 'pointer',
            }}
          >
            {loading ? (
              <span style={{ display:'inline-flex', alignItems:'center', justifyContent:'center', gap:10 }}>
                <Loader2 size={18} style={{ animation: 'spin 1s linear infinite' }} aria-hidden />
                AUTENTICANDO...
              </span>
            ) : (
              <span style={{ display:'inline-flex', alignItems:'center', justifyContent:'center', gap:10 }}>
                INGRESAR <ArrowRight size={18} aria-hidden />
              </span>
            )}
          </button>
        </form>

        <div style={styles.hint}>
          <span style={styles.hintText}>Demo: admin / admin123</span>
        </div>

        <div style={styles.footer}>
          Sistema de Triaje Clínico v1.0 • Confidencial
        </div>
      </div>
    </div>
  );
}

const styles = {
  wrapper: {
    minHeight: '100vh',
    background: '#020810',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    fontFamily: "'JetBrains Mono', 'Courier New', monospace",
    position: 'relative',
    overflow: 'hidden',
  },
  grid: {
    position: 'absolute',
    inset: 0,
    backgroundImage: `
      linear-gradient(rgba(0,168,107,0.04) 1px, transparent 1px),
      linear-gradient(90deg, rgba(0,168,107,0.04) 1px, transparent 1px)
    `,
    backgroundSize: '40px 40px',
  },
  orb: {
    position: 'absolute',
    width: 400,
    height: 400,
    borderRadius: '50%',
    filter: 'blur(80px)',
    pointerEvents: 'none',
  },
  card: {
    background: 'rgba(8, 15, 35, 0.92)',
    border: '1px solid rgba(0,168,107,0.3)',
    borderRadius: 16,
    padding: '48px 44px',
    width: 420,
    backdropFilter: 'blur(20px)',
    boxShadow: '0 0 60px rgba(0,168,107,0.08), 0 25px 50px rgba(0,0,0,0.7)',
    position: 'relative',
    zIndex: 1,
  },
  logoArea: {
    display: 'flex',
    alignItems: 'center',
    gap: 16,
    marginBottom: 24,
  },
  crossIcon: {
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    filter: 'drop-shadow(0 0 12px rgba(0,168,107,0.6))',
  },
  logoTitle: {
    fontSize: 26,
    fontWeight: 700,
    color: '#ffffff',
    letterSpacing: 5,
  },
  logoSub: {
    fontSize: 10,
    color: '#4ade80',
    letterSpacing: 3,
    marginTop: 2,
  },
  divider: {
    height: 1,
    background: 'linear-gradient(90deg, transparent, rgba(0,168,107,0.4), transparent)',
    marginBottom: 28,
  },
  heading: {
    color: '#e2e8f0',
    fontSize: 18,
    fontWeight: 600,
    margin: '0 0 6px 0',
    letterSpacing: 1,
  },
  subheading: {
    color: '#64748b',
    fontSize: 12,
    margin: '0 0 28px 0',
    letterSpacing: 1,
  },
  form: {
    display: 'flex',
    flexDirection: 'column',
    gap: 20,
  },
  field: {
    display: 'flex',
    flexDirection: 'column',
    gap: 8,
  },
  label: {
    fontSize: 10,
    color: '#00A86B',
    letterSpacing: 3,
    fontWeight: 600,
  },
  input: {
    background: 'rgba(15, 23, 42, 0.8)',
    border: '1px solid rgba(100,116,139,0.4)',
    borderRadius: 8,
    padding: '12px 16px',
    color: '#e2e8f0',
    fontSize: 14,
    fontFamily: "'JetBrains Mono', monospace",
    outline: 'none',
    transition: 'border-color 0.2s',
  },
  button: {
    background: 'linear-gradient(135deg, #00A86B, #0ea5e9)',
    border: 'none',
    borderRadius: 8,
    padding: '14px 24px',
    color: '#ffffff',
    fontSize: 13,
    fontWeight: 700,
    letterSpacing: 3,
    fontFamily: "'JetBrains Mono', monospace",
    marginTop: 8,
    transition: 'transform 0.2s, box-shadow 0.2s',
    boxShadow: '0 4px 20px rgba(0,168,107,0.35)',
  },
  hint: {
    marginTop: 20,
    textAlign: 'center',
  },
  hintText: {
    fontSize: 11,
    color: '#475569',
    letterSpacing: 1,
  },
  footer: {
    marginTop: 28,
    textAlign: 'center',
    fontSize: 10,
    color: '#334155',
    letterSpacing: 1,
  },
};

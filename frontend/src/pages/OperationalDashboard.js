import React, { useState, useEffect, useCallback } from 'react';
import {
  BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid,
  Tooltip, ResponsiveContainer, Legend
} from 'recharts';
import {
  LayoutDashboard,
  Stethoscope,
  Timer,
  Circle,
  Pause,
  Play,
  RefreshCw,
} from 'lucide-react';
import { statsAPI } from '../services/api';
import toast from 'react-hot-toast';

const URGENCY_CONFIG = {
  critico: { color: '#ef4444', bg: 'rgba(239,68,68,0.1)', label: 'Crítico' },
  alto:    { color: '#f97316', bg: 'rgba(249,115,22,0.1)', label: 'Alto' },
  moderado:{ color: '#eab308', bg: 'rgba(234,179,8,0.1)',  label: 'Moderado' },
  bajo:    { color: '#22c55e', bg: 'rgba(34,197,94,0.1)',  label: 'Bajo' },
};

function StatCard({ title, value, subtitle, color, icon, trend }) {
  return (
    <div style={{
      background: 'rgba(15, 23, 42, 0.8)',
      border: `1px solid ${color || 'rgba(100,116,139,0.2)'}30`,
      borderRadius: 12,
      padding: '20px 24px',
      position: 'relative',
      overflow: 'hidden',
    }}>
      <div style={{ position:'absolute', top:0, left:0, right:0, height:3, 
                    background: color || '#00A86B', opacity:0.8 }} />
      <div style={{ display:'flex', justifyContent:'space-between', alignItems:'flex-start' }}>
        <div>
          <div style={{ color:'#64748b', fontSize:11, letterSpacing:2, marginBottom:8, textTransform:'uppercase' }}>
            {title}
          </div>
          <div style={{ color:'#f8fafc', fontSize:36, fontWeight:700, lineHeight:1 }}>
            {value}
          </div>
          {subtitle && <div style={{ color:'#475569', fontSize:12, marginTop:6 }}>{subtitle}</div>}
        </div>
        <div style={{ opacity:0.65, color: color || '#00A86B', display:'flex', alignItems:'center', justifyContent:'center' }}>{icon}</div>
      </div>
    </div>
  );
}

export default function OperationalDashboard() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [lastRefresh, setLastRefresh] = useState(new Date());
  const [autoRefresh, setAutoRefresh] = useState(true);

  const loadStats = useCallback(async () => {
    try {
      const res = await statsAPI.operational();
      setStats(res.data);
      setLastRefresh(new Date());
    } catch (err) {
      toast.error('Error cargando estadísticas');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadStats();
  }, [loadStats]);

  useEffect(() => {
    if (!autoRefresh) return;
    const interval = setInterval(loadStats, 60000); // refresh every minute
    return () => clearInterval(interval);
  }, [autoRefresh, loadStats]);

  if (loading) return (
    <div style={{ display:'flex', alignItems:'center', justifyContent:'center', height:400, color:'#4ade80' }}>
      <div style={{ textAlign:'center' }}>
        <div style={{ display:'flex', justifyContent:'center', marginBottom:12 }}>
          <LayoutDashboard size={36} strokeWidth={1.25} aria-hidden />
        </div>
        <div style={{ fontFamily:'monospace', letterSpacing:2 }}>Cargando estadísticas...</div>
      </div>
    </div>
  );

  if (!stats) return null;

  const dist = stats.urgency_distribution || {};
  const total = stats.total_triages || 0;

  // Pie chart data
  const pieData = Object.entries(dist)
    .filter(([, v]) => v > 0)
    .map(([key, val]) => ({
      name: URGENCY_CONFIG[key]?.label || key,
      value: val,
      color: URGENCY_CONFIG[key]?.color || '#666',
    }));

  // Bar chart data (triages by hour)
  const byHourData = Object.entries(stats.triages_by_hour || {})
    .map(([h, count]) => ({ hora: `${h}:00`, triajes: count }))
    .sort((a, b) => parseInt(a.hora) - parseInt(b.hora));

  return (
    <div style={styles.page}>
      {/* Header */}
      <div style={styles.header}>
        <div>
          <h1 style={styles.pageTitle}>Dashboard Operacional</h1>
          <p style={styles.pageSubtitle}>
            {new Date(stats.date || Date.now()).toLocaleDateString('es-PE', {
              weekday:'long', year:'numeric', month:'long', day:'numeric'
            })}
          </p>
        </div>
        <div style={styles.headerActions}>
          <div style={styles.refreshInfo}>
            Actualizado: {lastRefresh.toLocaleTimeString('es-PE')}
          </div>
          <button
            type="button"
            style={{ ...styles.actionBtn, ...styles.actionBtnWithIcon, background: autoRefresh ? 'rgba(0,168,107,0.2)' : 'rgba(100,116,139,0.2)' }}
            onClick={() => setAutoRefresh(!autoRefresh)}
          >
            {autoRefresh ? <><Pause size={14} aria-hidden /> Auto</> : <><Play size={14} aria-hidden /> Auto</>}
          </button>
          <button type="button" style={{ ...styles.actionBtn, ...styles.actionBtnWithIcon }} onClick={loadStats}>
            <RefreshCw size={14} aria-hidden /> Actualizar
          </button>
        </div>
      </div>

      {/* KPI Cards */}
      <div style={styles.kpiGrid}>
        <StatCard
          title="Total Triajes Hoy"
          value={total}
          subtitle="Pacientes evaluados"
          color="#00A86B"
          icon={<Stethoscope size={32} strokeWidth={1.25} />}
        />
        <StatCard
          title="Tiempo Prom. Entre Triajes"
          value={`${stats.avg_time_between_triages || 0} min`}
          subtitle="Eficiencia operacional"
          color="#0ea5e9"
          icon={<Timer size={32} strokeWidth={1.25} />}
        />
        {Object.entries(URGENCY_CONFIG).map(([key, cfg]) => (
          <StatCard
            key={key}
            title={`Triajes ${cfg.label}s`}
            value={dist[key] || 0}
            subtitle={total > 0 ? `${((dist[key] || 0) / total * 100).toFixed(1)}% del total` : '—'}
            color={cfg.color}
            icon={<Circle size={30} fill={cfg.color} stroke={cfg.color} strokeWidth={1} />}
          />
        ))}
      </div>

      {/* Charts Row */}
      <div style={styles.chartsRow}>
        {/* Urgency Distribution Pie */}
        <div style={styles.chartCard}>
          <h3 style={styles.chartTitle}>Distribución por Urgencia</h3>
          {pieData.length > 0 ? (
            <ResponsiveContainer width="100%" height={280}>
              <PieChart>
                <Pie
                  data={pieData}
                  cx="50%"
                  cy="45%"
                  innerRadius={60}
                  outerRadius={100}
                  paddingAngle={3}
                  dataKey="value"
                >
                  {pieData.map((entry, i) => (
                    <Cell key={i} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{ background:'#0f172a', border:'1px solid #1e293b', borderRadius:8 }}
                  labelStyle={{ color:'#e2e8f0' }}
                  itemStyle={{ color:'#94a3b8' }}
                />
                <Legend
                  formatter={(val) => <span style={{ color:'#94a3b8', fontSize:12 }}>{val}</span>}
                />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <div style={styles.emptyState}>Sin datos hoy</div>
          )}
        </div>

        {/* Triages by Hour Bar Chart */}
        <div style={{ ...styles.chartCard, flex: 2 }}>
          <h3 style={styles.chartTitle}>Triajes por Hora</h3>
          {byHourData.length > 0 ? (
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={byHourData} margin={{ top:5, right:20, bottom:5, left:0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(100,116,139,0.15)" />
                <XAxis dataKey="hora" tick={{ fill:'#64748b', fontSize:11 }} />
                <YAxis tick={{ fill:'#64748b', fontSize:11 }} />
                <Tooltip
                  contentStyle={{ background:'#0f172a', border:'1px solid #1e293b', borderRadius:8 }}
                  labelStyle={{ color:'#e2e8f0' }}
                  itemStyle={{ color:'#4ade80' }}
                />
                <Bar dataKey="triajes" fill="#00A86B" radius={[4,4,0,0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div style={styles.emptyState}>Sin triajes registrados esta hora</div>
          )}
        </div>
      </div>

      {/* Symptoms Table */}
      <div style={styles.tableCard}>
        <h3 style={styles.chartTitle}>Síntomas Más Frecuentes Hoy</h3>
        {stats.top_symptoms?.length > 0 ? (
          <div style={styles.symptomsGrid}>
            {stats.top_symptoms.map((s, i) => (
              <div key={i} style={styles.symptomItem}>
                <span style={styles.symptomRank}>#{i+1}</span>
                <span style={styles.symptomName}>{s.symptom}</span>
                <div style={styles.symptomBar}>
                  <div style={{
                    height: '100%',
                    width: `${(s.count / (stats.top_symptoms[0]?.count || 1)) * 100}%`,
                    background: 'linear-gradient(90deg, #00A86B, #0ea5e9)',
                    borderRadius: 3,
                    transition: 'width 0.8s ease',
                  }} />
                </div>
                <span style={styles.symptomCount}>{s.count}</span>
              </div>
            ))}
          </div>
        ) : (
          <div style={styles.emptyState}>No hay datos de síntomas</div>
        )}
      </div>
    </div>
  );
}

const styles = {
  page: { display:'flex', flexDirection:'column', gap:20 },
  header: {
    display:'flex', justifyContent:'space-between', alignItems:'flex-start',
    marginBottom:4,
  },
  pageTitle: { color:'#f8fafc', fontSize:24, fontWeight:700, margin:0 },
  pageSubtitle: { color:'#64748b', fontSize:13, margin:'4px 0 0', textTransform:'capitalize' },
  headerActions: { display:'flex', alignItems:'center', gap:10 },
  refreshInfo: { color:'#475569', fontSize:11, fontFamily:'monospace' },
  actionBtn: {
    padding:'8px 14px',
    background:'rgba(100,116,139,0.15)',
    border:'1px solid rgba(100,116,139,0.25)',
    borderRadius:8,
    color:'#94a3b8',
    cursor:'pointer',
    fontSize:12,
  },
  actionBtnWithIcon: {
    display:'inline-flex',
    alignItems:'center',
    gap:6,
  },
  kpiGrid: {
    display:'grid',
    gridTemplateColumns:'repeat(auto-fill, minmax(200px, 1fr))',
    gap:16,
  },
  chartsRow: { display:'flex', gap:16, flexWrap:'wrap' },
  chartCard: {
    flex:1,
    minWidth:280,
    background:'rgba(15, 23, 42, 0.8)',
    border:'1px solid rgba(100,116,139,0.15)',
    borderRadius:12,
    padding:'20px 24px',
  },
  chartTitle: {
    color:'#e2e8f0', fontSize:14, fontWeight:600,
    margin:'0 0 16px', letterSpacing:0.5,
  },
  tableCard: {
    background:'rgba(15, 23, 42, 0.8)',
    border:'1px solid rgba(100,116,139,0.15)',
    borderRadius:12,
    padding:'20px 24px',
  },
  symptomsGrid: { display:'flex', flexDirection:'column', gap:10 },
  symptomItem: {
    display:'grid', alignItems:'center',
    gridTemplateColumns:'32px 120px 1fr 40px',
    gap:12,
  },
  symptomRank: { color:'#475569', fontSize:12, fontFamily:'monospace' },
  symptomName: { color:'#cbd5e1', fontSize:13, textTransform:'capitalize' },
  symptomBar: {
    height:6, background:'rgba(100,116,139,0.2)', borderRadius:3, overflow:'hidden',
  },
  symptomCount: { color:'#4ade80', fontSize:13, fontFamily:'monospace', textAlign:'right' },
  emptyState: {
    color:'#475569', textAlign:'center', padding:'40px 0', fontSize:13,
  },
};

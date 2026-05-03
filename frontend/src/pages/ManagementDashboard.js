import React, { useState, useEffect } from 'react';
import {
  LineChart, Line, BarChart, Bar, PieChart, Pie, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend
} from 'recharts';
import { Stethoscope, Users, BadgeCheck, Timer, TrendingUp } from 'lucide-react';
import { statsAPI } from '../services/api';
import toast from 'react-hot-toast';

const URGENCY_COLORS = {
  critico: '#ef4444', alto: '#f97316', moderado: '#eab308', bajo: '#22c55e'
};

export default function ManagementDashboard() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [months, setMonths] = useState(12);

  useEffect(() => {
    const load = async () => {
      setLoading(true);
      try {
        const res = await statsAPI.management({ months });
        setStats(res.data);
      } catch {
        toast.error('Error cargando métricas de gestión');
      } finally {
        setLoading(false);
      }
    };
    load();
  }, [months]);

  if (loading) return (
    <div style={{ display:'flex', alignItems:'center', justifyContent:'center', height:400, color:'#4ade80' }}>
      <div style={{ textAlign:'center' }}>
        <div style={{ display:'flex', justifyContent:'center', marginBottom:12 }}>
          <TrendingUp size={36} strokeWidth={1.25} aria-hidden />
        </div>
        <div style={{ fontFamily:'monospace', letterSpacing:2 }}>Cargando métricas...</div>
      </div>
    </div>
  );

  if (!stats) return null;

  const dist = stats.urgency_global_distribution || {};
  const pieData = Object.entries(dist)
    .filter(([, v]) => v > 0)
    .map(([key, val]) => ({
      name: key.charAt(0).toUpperCase() + key.slice(1),
      value: val,
      color: URGENCY_COLORS[key],
    }));

  return (
    <div style={styles.page}>
      {/* Header */}
      <div style={styles.header}>
        <div>
          <h1 style={styles.pageTitle}>Dashboard de Gestión</h1>
          <p style={styles.pageSubtitle}>Métricas históricas y análisis agregado</p>
        </div>
        <div style={styles.monthSelector}>
          {[3, 6, 12, 24].map(m => (
            <button
              key={m}
              style={{ ...styles.monthBtn, ...(months === m ? styles.monthBtnActive : {}) }}
              onClick={() => setMonths(m)}
            >
              {m} meses
            </button>
          ))}
        </div>
      </div>

      {/* Top KPIs */}
      <div style={styles.kpiRow}>
        {[
          { label:'Total Triajes', value: stats.total_triages || 0, Icon: Stethoscope, color:'#00A86B' },
          { label:'Total Pacientes', value: stats.total_patients || 0, Icon: Users, color:'#0ea5e9' },
          { label:'Cumplimiento Conductas', value: `${stats.conduct_compliance || 0}%`, Icon: BadgeCheck, color:'#a855f7' },
          { label:'Tiempo Prom. Atención', value: `${stats.avg_attention_time || 0} min`, Icon: Timer, color:'#f59e0b' },
        ].map((kpi, i) => (
          <div key={i} style={{ ...styles.kpiCard, borderTopColor: kpi.color }}>
            <div style={{ display:'flex', justifyContent:'space-between', alignItems:'flex-start' }}>
              <div>
                <div style={styles.kpiLabel}>{kpi.label}</div>
                <div style={{ ...styles.kpiValue, color: kpi.color }}>{kpi.value}</div>
              </div>
              <span style={{ opacity:0.5, color: kpi.color, display:'flex' }}>
                <kpi.Icon size={28} strokeWidth={1.25} aria-hidden />
              </span>
            </div>
          </div>
        ))}
      </div>

      {/* Monthly Evolution */}
      <div style={styles.chartCard}>
        <h3 style={styles.chartTitle}>Evolución Mensual de Triajes</h3>
        {stats.monthly_evolution?.length > 0 ? (
          <ResponsiveContainer width="100%" height={260}>
            <LineChart data={stats.monthly_evolution} margin={{ top:5, right:20, bottom:5, left:0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(100,116,139,0.15)" />
              <XAxis dataKey="month" tick={{ fill:'#64748b', fontSize:11 }} />
              <YAxis tick={{ fill:'#64748b', fontSize:11 }} />
              <Tooltip
                contentStyle={{ background:'#0f172a', border:'1px solid #1e293b', borderRadius:8 }}
                labelStyle={{ color:'#e2e8f0' }}
              />
              <Legend formatter={v => <span style={{ color:'#94a3b8', fontSize:12 }}>{v}</span>} />
              <Line type="monotone" dataKey="total" stroke="#00A86B" strokeWidth={2} dot={{ fill:'#00A86B', r:4 }} name="Total" />
              <Line type="monotone" dataKey="critical" stroke="#ef4444" strokeWidth={2} dot={{ fill:'#ef4444', r:3 }} name="Críticos" />
              <Line type="monotone" dataKey="high" stroke="#f97316" strokeWidth={2} dot={{ fill:'#f97316', r:3 }} name="Altos" />
            </LineChart>
          </ResponsiveContainer>
        ) : (
          <div style={styles.emptyState}>Sin datos en el período seleccionado</div>
        )}
      </div>

      {/* Two-column row */}
      <div style={styles.twoCol}>
        {/* Triages by User */}
        <div style={styles.chartCard}>
          <h3 style={styles.chartTitle}>Triajes por Profesional</h3>
          {stats.triages_by_user?.length > 0 ? (
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={stats.triages_by_user} layout="vertical" margin={{ left:20, right:20 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(100,116,139,0.15)" horizontal={false} />
                <XAxis type="number" tick={{ fill:'#64748b', fontSize:11 }} />
                <YAxis type="category" dataKey="user" tick={{ fill:'#94a3b8', fontSize:11 }} width={120} />
                <Tooltip
                  contentStyle={{ background:'#0f172a', border:'1px solid #1e293b', borderRadius:8 }}
                  itemStyle={{ color:'#4ade80' }}
                />
                <Bar dataKey="count" fill="#0ea5e9" radius={[0,4,4,0]} name="Triajes" />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div style={styles.emptyState}>Sin datos</div>
          )}
        </div>

        {/* Global Urgency Pie */}
        <div style={styles.chartCard}>
          <h3 style={styles.chartTitle}>Distribución Global de Urgencia</h3>
          {pieData.length > 0 ? (
            <ResponsiveContainer width="100%" height={240}>
              <PieChart>
                <Pie data={pieData} cx="50%" cy="45%" innerRadius={50} outerRadius={90}
                     paddingAngle={3} dataKey="value">
                  {pieData.map((entry, i) => (
                    <Cell key={i} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{ background:'#0f172a', border:'1px solid #1e293b', borderRadius:8 }}
                  itemStyle={{ color:'#94a3b8' }}
                />
                <Legend formatter={v => <span style={{ color:'#94a3b8', fontSize:11 }}>{v}</span>} />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <div style={styles.emptyState}>Sin datos</div>
          )}
        </div>
      </div>

      {/* Top Patients */}
      <div style={styles.tableCard}>
        <h3 style={styles.chartTitle}>Top 10 Pacientes con Más Triajes</h3>
        {stats.top_patients?.length > 0 ? (
          <table style={styles.table}>
            <thead>
              <tr>
                {['#', 'Paciente', 'N° Triajes', 'Último Triaje', 'Urgencia Frecuente'].map(h => (
                  <th key={h} style={styles.th}>{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {stats.top_patients.map((p, i) => {
                const urg = p.most_common_urgency;
                return (
                  <tr key={i} style={{ background: i % 2 === 0 ? 'rgba(15,23,42,0.5)' : 'transparent' }}>
                    <td style={styles.td}><span style={styles.rankBadge}>{i + 1}</span></td>
                    <td style={{ ...styles.td, color:'#e2e8f0', fontWeight:500 }}>{p.name}</td>
                    <td style={{ ...styles.td, color:'#00A86B', fontFamily:'monospace', textAlign:'center' }}>
                      {p.count}
                    </td>
                    <td style={{ ...styles.td, color:'#64748b', fontSize:12 }}>{p.last_triage}</td>
                    <td style={styles.td}>
                      <span style={{
                        padding:'2px 10px', borderRadius:12, fontSize:11,
                        background: `${URGENCY_COLORS[urg] || '#666'}22`,
                        color: URGENCY_COLORS[urg] || '#666',
                        border: `1px solid ${URGENCY_COLORS[urg] || '#666'}44`,
                      }}>
                        {urg}
                      </span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        ) : (
          <div style={styles.emptyState}>Sin datos</div>
        )}
      </div>
    </div>
  );
}

const styles = {
  page: { display:'flex', flexDirection:'column', gap:20 },
  header: { display:'flex', justifyContent:'space-between', alignItems:'flex-start' },
  pageTitle: { color:'#f8fafc', fontSize:24, fontWeight:700, margin:0 },
  pageSubtitle: { color:'#64748b', fontSize:13, margin:'4px 0 0' },
  monthSelector: { display:'flex', gap:8 },
  monthBtn: {
    padding:'6px 14px', background:'rgba(100,116,139,0.1)',
    border:'1px solid rgba(100,116,139,0.2)', borderRadius:20,
    color:'#64748b', cursor:'pointer', fontSize:12,
  },
  monthBtnActive: {
    background:'rgba(0,168,107,0.15)',
    border:'1px solid rgba(0,168,107,0.4)',
    color:'#4ade80',
  },
  kpiRow: {
    display:'grid', gridTemplateColumns:'repeat(auto-fill, minmax(200px, 1fr))', gap:16,
  },
  kpiCard: {
    background:'rgba(15,23,42,0.8)',
    border:'1px solid rgba(100,116,139,0.15)',
    borderTop:'3px solid',
    borderRadius:12, padding:'18px 20px',
  },
  kpiLabel: { color:'#64748b', fontSize:11, letterSpacing:2, textTransform:'uppercase', marginBottom:8 },
  kpiValue: { fontSize:32, fontWeight:700, lineHeight:1 },
  twoCol: { display:'flex', gap:16, flexWrap:'wrap' },
  chartCard: {
    flex:1, minWidth:280,
    background:'rgba(15,23,42,0.8)',
    border:'1px solid rgba(100,116,139,0.15)',
    borderRadius:12, padding:'20px 24px',
  },
  chartTitle: { color:'#e2e8f0', fontSize:14, fontWeight:600, margin:'0 0 16px', letterSpacing:0.5 },
  tableCard: {
    background:'rgba(15,23,42,0.8)',
    border:'1px solid rgba(100,116,139,0.15)',
    borderRadius:12, padding:'20px 24px',
  },
  table: { width:'100%', borderCollapse:'collapse' },
  th: {
    padding:'10px 12px', textAlign:'left',
    color:'#475569', fontSize:11, letterSpacing:2, textTransform:'uppercase',
    borderBottom:'1px solid rgba(100,116,139,0.2)',
  },
  td: { padding:'10px 12px', color:'#94a3b8', fontSize:13 },
  rankBadge: {
    display:'inline-flex', width:24, height:24,
    alignItems:'center', justifyContent:'center',
    background:'rgba(100,116,139,0.2)', borderRadius:'50%',
    color:'#64748b', fontSize:11, fontFamily:'monospace',
  },
  emptyState: { color:'#475569', textAlign:'center', padding:'40px 0', fontSize:13 },
};

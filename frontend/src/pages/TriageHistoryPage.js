import React, { useState, useEffect } from 'react';
import { useLocation } from 'react-router-dom';
import {
  ClipboardList,
  Stethoscope,
  Clock,
  Link2,
  TriangleAlert,
  User,
  HeartPulse,
  Bot,
  Pin,
  X,
  RefreshCw,
  Download,
} from 'lucide-react';
import { triageAPI, reportsAPI } from '../services/api';
import toast from 'react-hot-toast';

const URGENCY_CONFIG = {
  critico: { color:'#ef4444', bg:'rgba(239,68,68,0.1)', label:'Crítico' },
  alto:    { color:'#f97316', bg:'rgba(249,115,22,0.1)', label:'Alto' },
  moderado:{ color:'#eab308', bg:'rgba(234,179,8,0.1)',  label:'Moderado' },
  bajo:    { color:'#22c55e', bg:'rgba(34,197,94,0.1)',  label:'Bajo' },
};
const STATUS_CONFIG = {
  pendiente:   { color:'#94a3b8', label:'Pendiente' },
  en_atencion: { color:'#3b82f6', label:'En Atención' },
  atendido:    { color:'#22c55e', label:'Atendido' },
  derivado:    { color:'#f97316', label:'Derivado' },
  alta:        { color:'#a855f7', label:'Alta' },
};

export default function TriageHistoryPage() {
  const location = useLocation();
  const [triages, setTriages] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [selected, setSelected] = useState(null);
  const [filters, setFilters] = useState({ 
    urgency_level: '', 
    status: '', 
    date_from: '', 
    date_to: '',
    patient_id: location.state?.patientId || '' 
  });
  const [updatingStatus, setUpdatingStatus] = useState(false);
  const [exporting, setExporting] = useState(false);

  useEffect(() => {
    if (location.state?.patientId) {
      setFilters(prev => ({ ...prev, patient_id: location.state.patientId }));
      toast.success(`Filtrando historial de: ${location.state.patientName}`);
    }
  }, [location.state]);

  const load = async (p = 1) => {
    setLoading(true);
    try {
      const params = { skip: (p - 1) * 10, limit: 10 };
      if (filters.urgency_level) params.urgency_level = filters.urgency_level;
      if (filters.status) params.status = filters.status;
      if (filters.patient_id) params.patient_id = filters.patient_id;
      if (filters.date_from) params.date_from = new Date(filters.date_from).toISOString();
      if (filters.date_to) params.date_to = new Date(filters.date_to + 'T23:59:59').toISOString();
      const res = await triageAPI.list(params);
      setTriages(res.data.items);
      setTotal(res.data.total);
    } catch { toast.error('Error cargando historial'); }
    finally { setLoading(false); }
  };

  useEffect(() => { 
    setPage(1);
    load(1); 
  }, [filters]);

  const handlePageChange = (newPage) => {
    setPage(newPage);
    load(newPage);
  };

  const handleStatusUpdate = async (triageId, newStatus) => {
    setUpdatingStatus(true);
    try {
      await triageAPI.update(triageId, { status: newStatus });
      toast.success('Estado actualizado');
      await load();
      if (selected?.id === triageId) {
        setSelected(prev => ({ ...prev, status: newStatus }));
      }
    } catch { toast.error('Error actualizando estado'); } finally { setUpdatingStatus(false); }
  };

  const handleExportPDF = async () => {
    setExporting(true);
    try {
      await reportsAPI.exportHistoryPDF();
      toast.success('Historial de triajes exportado a PDF');
    } catch {
      toast.error('Error al exportar PDF');
    } finally {
      setExporting(false);
    }
  };

  const formatDate = (d) => new Date(d).toLocaleString('es-PE', {
    day:'2-digit', month:'2-digit', year:'numeric', hour:'2-digit', minute:'2-digit'
  });

  return (
    <div style={styles.page}>
      <div style={styles.header}>
        <div>
          <h1 style={styles.pageTitle}>Historial de Triajes</h1>
          <p style={styles.pageSubtitle}>{triages.length} registros encontrados</p>
        </div>
        <div style={{ display: 'flex', gap: 12 }}>
          <button 
            type="button" 
            style={{ ...styles.exportBtn, ...styles.refreshBtnInner }} 
            onClick={handleExportPDF}
            disabled={exporting}
          >
            <Download size={14} aria-hidden /> {exporting ? 'Exportando...' : 'Exportar PDF'}
          </button>
          <button type="button" style={{ ...styles.refreshBtn, ...styles.refreshBtnInner }} onClick={load}>
            <RefreshCw size={14} aria-hidden /> Actualizar
          </button>
        </div>
      </div>

      {/* Filters */}
      <div style={styles.filtersBar}>
        <select value={filters.urgency_level}
          onChange={e => setFilters({...filters, urgency_level: e.target.value})}
          style={styles.filterSelect}>
          <option value="">Todas las urgencias</option>
          {Object.entries(URGENCY_CONFIG).map(([k,v]) => (
            <option key={k} value={k}>{v.label}</option>
          ))}
        </select>
        <select value={filters.status}
          onChange={e => setFilters({...filters, status: e.target.value})}
          style={styles.filterSelect}>
          <option value="">Todos los estados</option>
          {Object.entries(STATUS_CONFIG).map(([k,v]) => (
            <option key={k} value={k}>{v.label}</option>
          ))}
        </select>
        <input type="date" value={filters.date_from}
          onChange={e => setFilters({...filters, date_from: e.target.value})}
          style={styles.filterInput} placeholder="Desde" />
        <input type="date" value={filters.date_to}
          onChange={e => setFilters({...filters, date_to: e.target.value})}
          style={styles.filterInput} placeholder="Hasta" />
        <button style={styles.filterBtn} onClick={load}>Filtrar</button>
        <button style={styles.clearBtn} onClick={() => {
          setFilters({ urgency_level:'', status:'', date_from:'', date_to:'' });
          setTimeout(load, 50);
        }}>Limpiar</button>
      </div>

      <div style={styles.layout}>
        {/* List */}
        <div style={{ flex: 2 }}>
          {loading ? (
            <div style={styles.emptyState}>Cargando historial...</div>
          ) : triages.length === 0 ? (
            <div style={styles.emptyState}>
              <div style={{ display:'flex', justifyContent:'center', marginBottom:12, color:'#475569' }}>
                <ClipboardList size={40} strokeWidth={1.25} aria-hidden />
              </div>
              <div>No se encontraron triajes con los filtros aplicados</div>
            </div>
          ) : (
            <div style={styles.triageList}>
              {triages.map(t => {
                const ucfg = URGENCY_CONFIG[t.urgency_level] || {};
                const scfg = STATUS_CONFIG[t.status] || {};
                const isSelected = selected?.id === t.id;
                return (
                  <div key={t.id}
                    style={{ ...styles.triageCard, ...(isSelected ? styles.triageCardSelected : {}) }}
                    onClick={() => setSelected(t)}>
                    {/* Left urgency bar */}
                    <div style={{ width:4, background: ucfg.color || '#666', borderRadius:'4px 0 0 4px', flexShrink:0 }} />
                    
                    <div style={{ flex:1, padding:'14px 16px' }}>
                      <div style={styles.triageCardHeader}>
                        <div>
                          <span style={styles.patientName}>{t.patient?.full_name || `Paciente #${t.patient_id}`}</span>
                          <span style={{ color:'#475569', fontSize:11, marginLeft:8 }}>#{t.id}</span>
                        </div>
                        <div style={{ display:'flex', gap:8, alignItems:'center' }}>
                          <span style={{
                            padding:'2px 10px', borderRadius:12, fontSize:11,
                            background: ucfg.bg, color: ucfg.color,
                            border: `1px solid ${ucfg.color}44`,
                          }}>{ucfg.label}</span>
                          <span style={{ color: scfg.color, fontSize:11 }}>● {scfg.label}</span>
                        </div>
                      </div>
                      
                      <p style={styles.symptoms}>{t.main_symptoms.slice(0, 100)}{t.main_symptoms.length > 100 ? '...' : ''}</p>
                      
                      <div style={styles.triageMeta}>
                        <span style={styles.metaItem}>
                          <Stethoscope size={12} aria-hidden /> {t.user?.full_name || 'N/A'}
                        </span>
                        <span style={styles.metaItem}>
                          <Clock size={12} aria-hidden /> {formatDate(t.created_at)}
                        </span>
                        {t.hce_synced && (
                          <span style={{ ...styles.metaItem, color:'#4ade80' }}>
                            <Link2 size={12} aria-hidden /> HCE
                          </span>
                        )}
                        {t.alert_sent && (
                          <span style={{ ...styles.metaItem, color:'#f87171' }}>
                            <TriangleAlert size={12} aria-hidden /> Alerta
                          </span>
                        )}
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
          
          {/* PAGINACIÓN */}
          {total > 10 && (
            <div style={styles.pagination}>
              <button 
                disabled={page === 1} 
                onClick={() => handlePageChange(page - 1)}
                style={page === 1 ? styles.pageBtnDisabled : styles.pageBtn}
              >
                Anterior
              </button>
              <span style={styles.pageInfo}>
                {page} / {Math.ceil(total / 10)}
              </span>
              <button 
                disabled={page >= Math.ceil(total / 10)} 
                onClick={() => handlePageChange(page + 1)}
                style={page >= Math.ceil(total / 10) ? styles.pageBtnDisabled : styles.pageBtn}
              >
                Siguiente
              </button>
            </div>
          )}
        </div>

        {/* Detail panel */}
        <div style={{ flex:1, minWidth:300 }}>
          <div style={styles.detailPanel}>
            {!selected ? (
              <div style={styles.detailEmpty}>
                <div style={{ display:'flex', justifyContent:'center', marginBottom:12, opacity:0.25, color:'#64748b' }}>
                  <ClipboardList size={40} strokeWidth={1.25} aria-hidden />
                </div>
                <p style={{ color:'#475569', fontSize:13, textAlign:'center' }}>
                  Selecciona un triaje para ver el detalle
                </p>
              </div>
            ) : (() => {
              const ucfg = URGENCY_CONFIG[selected.urgency_level] || {};
              const scfg = STATUS_CONFIG[selected.status] || {};
              return (
                <div>
                  <div style={styles.detailHeader}>
                    <span style={{ color:'#64748b', fontSize:10, letterSpacing:2, fontFamily:'monospace' }}>
                      TRIAJE #{selected.id}
                    </span>
                    <button type="button" style={styles.closeDetailBtn} onClick={() => setSelected(null)} aria-label="Cerrar detalle">
                      <X size={18} aria-hidden />
                    </button>
                  </div>

                  <div style={{
                    background: ucfg.bg, border:`1px solid ${ucfg.color}33`,
                    borderRadius:8, padding:'12px', marginBottom:16, textAlign:'center'
                  }}>
                    <div style={{ color: ucfg.color, fontWeight:700, fontSize:18, letterSpacing:3 }}>
                      {ucfg.label}
                    </div>
                    <div style={{ color:'#64748b', fontSize:10, marginTop:2 }}>NIVEL DE URGENCIA</div>
                  </div>

                  <div style={styles.detailSection}>
                    <div style={styles.detailSectionTitle}>
                      <User size={12} aria-hidden /> PACIENTE
                    </div>
                    <div style={{ color:'#e2e8f0', fontWeight:500, marginBottom:4 }}>
                      {selected.patient?.full_name}
                    </div>
                    {selected.patient?.dni && (
                      <div style={{ color:'#64748b', fontSize:12 }}>DNI: {selected.patient.dni}</div>
                    )}
                  </div>

                  <div style={styles.detailSection}>
                    <div style={styles.detailSectionTitle}>
                      <HeartPulse size={12} aria-hidden /> SIGNOS VITALES
                    </div>
                    <div style={styles.vitalsGrid}>
                      {[
                        { label:'PA', value: selected.bp_systolic ? `${selected.bp_systolic}/${selected.bp_diastolic}` : null, unit:'mmHg' },
                        { label:'FC', value: selected.heart_rate, unit:'lpm' },
                        { label:'Temp', value: selected.temperature, unit:'°C' },
                        { label:'SatO2', value: selected.oxygen_saturation, unit:'%' },
                        { label:'FR', value: selected.respiratory_rate, unit:'rpm' },
                        { label:'Dolor', value: selected.pain_scale, unit:'/10' },
                      ].filter(v => v.value != null).map((v, i) => (
                        <div key={i} style={styles.vitalItem}>
                          <div style={styles.vitalLabel}>{v.label}</div>
                          <div style={styles.vitalValue}>{v.value}<span style={styles.vitalUnit}>{v.unit}</span></div>
                        </div>
                      ))}
                    </div>
                  </div>

                  <div style={styles.detailSection}>
                    <div style={styles.detailSectionTitle}>
                      <ClipboardList size={12} aria-hidden /> SÍNTOMAS
                    </div>
                    <p style={{ color:'#cbd5e1', fontSize:13, lineHeight:1.6, margin:0 }}>{selected.main_symptoms}</p>
                    {selected.symptom_duration && (
                      <div style={{ color:'#64748b', fontSize:11, marginTop:6 }}>
                        Duración: {selected.symptom_duration}
                      </div>
                    )}
                  </div>

                  <div style={styles.detailSection}>
                    <div style={styles.detailSectionTitle}>
                      <Bot size={12} aria-hidden /> EVALUACIÓN IA
                    </div>
                    <p style={{ color:'#94a3b8', fontSize:12, lineHeight:1.6, margin:'0 0 8px' }}>
                      {selected.ai_suggested_conduct}
                    </p>
                    {selected.ai_differential_diagnosis?.length > 0 && (
                      <div>
                        <div style={{ color:'#475569', fontSize:10, letterSpacing:1, marginBottom:4 }}>
                          DIFERENCIALES:
                        </div>
                        {selected.ai_differential_diagnosis.map((d, i) => (
                          <div key={i} style={{ color:'#64748b', fontSize:11, marginBottom:2 }}>• {d}</div>
                        ))}
                      </div>
                    )}
                    {selected.ai_confidence && (
                      <div style={{ color:'#4ade80', fontSize:11, marginTop:8 }}>
                        Confianza: {(selected.ai_confidence * 100).toFixed(0)}%
                      </div>
                    )}
                  </div>

                  <div style={styles.detailSection}>
                    <div style={styles.detailSectionTitle}>
                      <Pin size={12} aria-hidden /> ESTADO
                    </div>
                    <div style={{ display:'flex', flexWrap:'wrap', gap:6 }}>
                      {Object.entries(STATUS_CONFIG).map(([k, v]) => (
                        <button key={k}
                          disabled={updatingStatus}
                          onClick={() => handleStatusUpdate(selected.id, k)}
                          style={{
                            padding:'5px 12px', borderRadius:16, fontSize:11, cursor:'pointer',
                            border: `1px solid ${v.color}44`,
                            background: selected.status === k ? `${v.color}22` : 'transparent',
                            color: selected.status === k ? v.color : '#475569',
                            fontWeight: selected.status === k ? 700 : 400,
                          }}>
                          {v.label}
                        </button>
                      ))}
                    </div>
                  </div>

                  <div style={{ color:'#334155', fontSize:10, fontFamily:'monospace' }}>
                    {formatDate(selected.created_at)} · {selected.user?.full_name}
                  </div>
                </div>
              );
            })()}
          </div>
        </div>
      </div>
    </div>
  );
}

const styles = {
  page: { display:'flex', flexDirection:'column', gap:20 },
  header: { display:'flex', justifyContent:'space-between', alignItems:'flex-start' },
  pageTitle: { color:'#f8fafc', fontSize:24, fontWeight:700, margin:0 },
  pageSubtitle: { color:'#64748b', fontSize:13, margin:'4px 0 0' },
  refreshBtn: {
    padding:'8px 16px', background:'rgba(15,23,42,0.8)',
    border:'1px solid rgba(100,116,139,0.2)', borderRadius:8, color:'#e2e8f0', fontSize:13, fontWeight:600, cursor:'pointer',
  },
  exportBtn: {
    padding:'8px 16px', background:'rgba(100,116,139,0.1)',
    border:'1px solid rgba(100,116,139,0.2)', borderRadius:8, color:'#e2e8f0', fontSize:13, fontWeight:600, cursor:'pointer',
  },
  refreshBtnInner: {
    display:'inline-flex',
    alignItems:'center',
    gap:6,
  },
  filtersBar: {
    display:'flex', gap:10, flexWrap:'wrap', alignItems:'center',
    background:'rgba(15,23,42,0.8)', border:'1px solid rgba(100,116,139,0.15)',
    borderRadius:10, padding:'14px 16px',
  },
  filterSelect: {
    padding:'8px 12px', background:'rgba(2,8,16,0.8)',
    border:'1px solid rgba(100,116,139,0.25)', borderRadius:8,
    color:'#94a3b8', fontSize:12, cursor:'pointer', outline:'none',
  },
  filterInput: {
    padding:'8px 12px', background:'rgba(2,8,16,0.8)',
    border:'1px solid rgba(100,116,139,0.25)', borderRadius:8,
    color:'#94a3b8', fontSize:12, outline:'none',
  },
  filterBtn: {
    padding:'8px 16px', background:'rgba(0,168,107,0.15)',
    border:'1px solid rgba(0,168,107,0.3)', borderRadius:8, color:'#4ade80', cursor:'pointer', fontSize:12,
  },
  clearBtn: {
    padding:'8px 14px', background:'transparent',
    border:'1px solid rgba(100,116,139,0.2)', borderRadius:8, color:'#64748b', cursor:'pointer', fontSize:12,
  },
  layout: { display:'flex', gap:16, alignItems:'flex-start', flexWrap:'wrap' },
  triageList: { display:'flex', flexDirection:'column', gap:8 },
  triageCard: {
    display:'flex', background:'rgba(15,23,42,0.8)',
    border:'1px solid rgba(100,116,139,0.15)', borderRadius:10,
    cursor:'pointer', overflow:'hidden', transition:'border-color 0.15s',
  },
  triageCardSelected: { border:'1px solid rgba(0,168,107,0.4)', background:'rgba(15,23,42,0.95)' },
  triageCardHeader: { display:'flex', justifyContent:'space-between', alignItems:'center', marginBottom:6 },
  patientName: { color:'#e2e8f0', fontWeight:500, fontSize:14 },
  symptoms: { color:'#64748b', fontSize:12, margin:'0 0 8px', lineHeight:1.5 },
  triageMeta: { display:'flex', flexWrap:'wrap', gap:12, color:'#475569', fontSize:11 },
  metaItem: { display:'inline-flex', alignItems:'center', gap:4 },
  detailPanel: {
    background:'rgba(15,23,42,0.9)', border:'1px solid rgba(100,116,139,0.2)',
    borderRadius:12, padding:'20px', position:'sticky', top:80, minHeight:200,
  },
  detailEmpty: {
    display:'flex', flexDirection:'column', alignItems:'center', justifyContent:'center', padding:'40px 20px',
  },
  detailHeader: { display:'flex', justifyContent:'space-between', alignItems:'center', marginBottom:16 },
  closeDetailBtn: {
    background:'none', border:'none', color:'#475569', cursor:'pointer',
    display:'flex', alignItems:'center', justifyContent:'center', padding:2,
  },
  detailSection: {
    background:'rgba(2,8,16,0.4)', borderRadius:8, padding:'12px', marginBottom:12,
  },
  detailSectionTitle: {
    color:'#475569', fontSize:9, letterSpacing:2, textTransform:'uppercase', marginBottom:8,
    display:'flex', alignItems:'center', gap:6,
  },
  vitalsGrid: { display:'grid', gridTemplateColumns:'repeat(3,1fr)', gap:8 },
  vitalItem: {
    background:'rgba(15,23,42,0.6)', borderRadius:6, padding:'8px',
    textAlign:'center',
  },
  vitalLabel: { color:'#475569', fontSize:9, letterSpacing:1, textTransform:'uppercase', marginBottom:3 },
  vitalValue: { color:'#e2e8f0', fontSize:14, fontWeight:600, fontFamily:'monospace' },
  vitalUnit: { color:'#64748b', fontSize:9, marginLeft:2 },
  emptyState: { color:'#475569', textAlign:'center', padding:'60px', fontSize:13 },
  pagination: {
    display: 'flex', justifyContent: 'center', alignItems: 'center',
    gap: 16, marginTop: 16, paddingBottom: 10,
  },
  pageBtn: {
    padding: '6px 12px', background: 'rgba(100,116,139,0.1)',
    border: '1px solid rgba(100,116,139,0.2)', borderRadius: 8,
    color: '#e2e8f0', fontSize: 12, fontWeight: 600, cursor: 'pointer',
  },
  pageBtnDisabled: {
    padding: '6px 12px', background: 'rgba(100,116,139,0.05)',
    border: '1px solid rgba(100,116,139,0.1)', borderRadius: 8,
    color: '#475569', fontSize: 12, fontWeight: 600, cursor: 'not-allowed',
  },
  pageInfo: {
    color: '#64748b', fontSize: 12, fontWeight: 500, minWidth: 60, textAlign: 'center',
  },
};

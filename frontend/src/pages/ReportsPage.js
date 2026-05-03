import React, { useState } from 'react';
import {
  BarChart3,
  TrendingUp,
  Calendar,
  FileText,
  Loader2,
  Download,
  Info,
  Check,
  ArrowRight,
} from 'lucide-react';
import { reportsAPI } from '../services/api';
import toast from 'react-hot-toast';

export default function ReportsPage() {
  const [reportType, setReportType] = useState('operational');
  const [dateFrom, setDateFrom] = useState(new Date(Date.now() - 30*24*60*60*1000).toISOString().slice(0,10));
  const [dateTo, setDateTo] = useState(new Date().toISOString().slice(0,10));
  const [generating, setGenerating] = useState(false);

  const handleGenerate = async () => {
    setGenerating(true);
    try {
      await reportsAPI.generatePDF(reportType, new Date(dateFrom).toISOString(), new Date(dateTo + 'T23:59:59').toISOString());
      toast.success('PDF generado y descargado correctamente');
    } catch {
      toast.error('Error generando el reporte');
    } finally {
      setGenerating(false);
    }
  };

  const REPORT_TYPES = [
    {
      key: 'operational',
      Icon: BarChart3,
      title: 'Reporte Operacional',
      desc: 'Estadísticas del día: distribución de urgencias, triajes por hora, síntomas frecuentes y tiempo promedio entre atenciones.',
      color: '#00A86B',
      sections: ['Resumen ejecutivo', 'Distribución por urgencia', 'Triajes por hora del día', 'Top síntomas frecuentes'],
    },
    {
      key: 'management',
      Icon: TrendingUp,
      title: 'Reporte de Gestión',
      desc: 'Métricas históricas: evolución mensual, productividad por profesional, top pacientes y cumplimiento de conductas.',
      color: '#0ea5e9',
      sections: ['Resumen ejecutivo', 'Evolución mensual', 'Triajes por profesional', 'Top 10 pacientes', 'Cumplimiento conductas'],
    },
  ];

  return (
    <div style={styles.page}>
      <div style={styles.header}>
        <div>
          <h1 style={styles.pageTitle}>Reportes PDF</h1>
          <p style={styles.pageSubtitle}>Generación de informes ejecutivos y operacionales</p>
        </div>
      </div>

      {/* Report type selector */}
      <div style={styles.typeGrid}>
        {REPORT_TYPES.map(r => (
          <div key={r.key}
            style={{
              ...styles.typeCard,
              borderColor: reportType === r.key ? r.color + '66' : 'rgba(100,116,139,0.15)',
              background: reportType === r.key ? `${r.color}0a` : 'rgba(15,23,42,0.8)',
              cursor: 'pointer',
            }}
            onClick={() => setReportType(r.key)}>
            <div style={styles.typeCardHeader}>
              <div style={{ display:'flex', alignItems:'center', gap:12 }}>
                <span style={{ display:'flex', color: r.color, opacity: reportType === r.key ? 1 : 0.75 }}>
                  <r.Icon size={28} strokeWidth={1.5} aria-hidden />
                </span>
                <div>
                  <div style={{ color:'#e2e8f0', fontWeight:600, fontSize:15 }}>{r.title}</div>
                  <div style={{ color:'#64748b', fontSize:11, marginTop:2 }}>PDF descargable</div>
                </div>
              </div>
              <div style={{
                width:22, height:22, borderRadius:'50%',
                border: `2px solid ${reportType === r.key ? r.color : '#334155'}`,
                background: reportType === r.key ? r.color : 'transparent',
                display:'flex', alignItems:'center', justifyContent:'center',
                flexShrink:0,
              }}>
                {reportType === r.key && <Check size={14} color="white" strokeWidth={3} aria-hidden />}
              </div>
            </div>
            <p style={{ color:'#64748b', fontSize:12, lineHeight:1.6, margin:'12px 0' }}>{r.desc}</p>
            <div style={styles.sectionsList}>
              {r.sections.map((s, i) => (
                <span key={i} style={{ ...styles.sectionTag, borderColor: r.color + '33', color: reportType === r.key ? r.color : '#475569' }}>
                  {s}
                </span>
              ))}
            </div>
          </div>
        ))}
      </div>

      {/* Date range */}
      <div style={styles.configCard}>
        <div style={styles.configHeader}>
          <span style={{ display:'flex', color:'#64748b' }}><Calendar size={18} aria-hidden /></span>
          <h3 style={styles.configTitle}>Rango de Fechas</h3>
        </div>
        <div style={styles.dateRow}>
          <div style={styles.dateField}>
            <label style={styles.label}>FECHA INICIO</label>
            <input type="date" value={dateFrom}
              onChange={e => setDateFrom(e.target.value)}
              style={styles.input} />
          </div>
          <div style={{ ...styles.dateSep, display:'flex', alignItems:'center', paddingBottom:10 }}>
            <ArrowRight size={18} aria-hidden />
          </div>
          <div style={styles.dateField}>
            <label style={styles.label}>FECHA FIN</label>
            <input type="date" value={dateTo}
              onChange={e => setDateTo(e.target.value)}
              style={styles.input} />
          </div>
          <div style={styles.quickRange}>
            {[
              { label:'Hoy', days:0 },
              { label:'7 días', days:7 },
              { label:'30 días', days:30 },
              { label:'90 días', days:90 },
            ].map(q => (
              <button key={q.label} style={styles.quickBtn}
                onClick={() => {
                  const to = new Date();
                  const from = new Date(to.getTime() - q.days * 24 * 60 * 60 * 1000);
                  setDateFrom(from.toISOString().slice(0,10));
                  setDateTo(to.toISOString().slice(0,10));
                }}>
                {q.label}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Preview info */}
      <div style={styles.previewCard}>
        <div style={styles.previewHeader}>
          <span style={{ display:'flex', color:'#64748b' }}><FileText size={18} aria-hidden /></span>
          <h3 style={styles.configTitle}>Vista Previa del Reporte</h3>
        </div>
        <div style={styles.previewContent}>
          <div style={styles.previewItem}>
            <span style={styles.previewLabel}>Tipo</span>
            <span style={styles.previewValue}>
              {REPORT_TYPES.find(r => r.key === reportType)?.title}
            </span>
          </div>
          <div style={styles.previewItem}>
            <span style={styles.previewLabel}>Período</span>
            <span style={styles.previewValue}>
              {new Date(dateFrom).toLocaleDateString('es-PE')} — {new Date(dateTo).toLocaleDateString('es-PE')}
            </span>
          </div>
          <div style={styles.previewItem}>
            <span style={styles.previewLabel}>Días cubiertos</span>
            <span style={styles.previewValue}>
              {Math.round((new Date(dateTo) - new Date(dateFrom)) / (24*60*60*1000)) + 1} días
            </span>
          </div>
          <div style={styles.previewItem}>
            <span style={styles.previewLabel}>Formato</span>
            <span style={styles.previewValue}>PDF A4 (descarga automática)</span>
          </div>
          <div style={styles.previewItem}>
            <span style={styles.previewLabel}>Contenido</span>
            <span style={styles.previewValue}>
              {REPORT_TYPES.find(r => r.key === reportType)?.sections.join(' · ')}
            </span>
          </div>
        </div>
      </div>

      {/* Generate button */}
      <button
        type="button"
        onClick={handleGenerate}
        disabled={generating}
        style={{
          ...styles.generateBtn,
          ...styles.generateBtnInner,
          opacity: generating ? 0.7 : 1,
          cursor: generating ? 'not-allowed' : 'pointer',
        }}>
        {generating ? (
          <span style={{ display:'inline-flex', alignItems:'center', gap:10 }}>
            <Loader2 size={20} style={{ animation: 'spin 1s linear infinite' }} aria-hidden />
            GENERANDO PDF...
          </span>
        ) : (
          <span style={{ display:'inline-flex', alignItems:'center', gap:10 }}>
            <Download size={20} aria-hidden />
            GENERAR Y DESCARGAR PDF
          </span>
        )}
      </button>

      {/* Info note */}
      <div style={styles.infoNote}>
        <span style={{ display:'flex', color:'#0ea5e9', flexShrink:0 }}><Info size={18} aria-hidden /></span>
        <p style={{ color:'#475569', fontSize:12, margin:0, lineHeight:1.6 }}>
          El reporte se genera en tiempo real con los datos del sistema y se descarga automáticamente en formato PDF.
          Los gráficos y tablas incluyen información del período seleccionado.
          Para reportes históricos extensos (más de 90 días), el tiempo de generación puede ser mayor.
        </p>
      </div>
    </div>
  );
}

const styles = {
  page: { display:'flex', flexDirection:'column', gap:20 },
  header: { marginBottom:4 },
  pageTitle: { color:'#f8fafc', fontSize:24, fontWeight:700, margin:0 },
  pageSubtitle: { color:'#64748b', fontSize:13, margin:'4px 0 0' },
  typeGrid: { display:'grid', gridTemplateColumns:'1fr 1fr', gap:16 },
  typeCard: {
    border:'1px solid', borderRadius:12, padding:'20px 24px',
    transition:'all 0.2s',
  },
  typeCardHeader: { display:'flex', justifyContent:'space-between', alignItems:'flex-start' },
  sectionsList: { display:'flex', flexWrap:'wrap', gap:6 },
  sectionTag: {
    padding:'3px 10px', borderRadius:12, fontSize:10,
    border:'1px solid', background:'transparent',
  },
  configCard: {
    background:'rgba(15,23,42,0.8)', border:'1px solid rgba(100,116,139,0.15)',
    borderRadius:12, padding:'20px 24px',
  },
  configHeader: { display:'flex', alignItems:'center', gap:10, marginBottom:16 },
  configTitle: { color:'#e2e8f0', fontSize:14, fontWeight:600, margin:0 },
  dateRow: { display:'flex', alignItems:'flex-end', gap:16, flexWrap:'wrap' },
  dateField: { display:'flex', flexDirection:'column', gap:6 },
  dateSep: { color:'#475569' },
  generateBtnInner: {
    display:'inline-flex',
    alignItems:'center',
    justifyContent:'center',
    gap:10,
  },
  quickRange: { display:'flex', gap:8, flexWrap:'wrap', paddingBottom:2 },
  quickBtn: {
    padding:'8px 14px', background:'rgba(100,116,139,0.1)',
    border:'1px solid rgba(100,116,139,0.2)', borderRadius:8,
    color:'#64748b', cursor:'pointer', fontSize:12,
  },
  label: { color:'#64748b', fontSize:10, letterSpacing:2, textTransform:'uppercase', fontWeight:600 },
  input: {
    background:'rgba(2,8,16,0.8)', border:'1px solid rgba(100,116,139,0.3)',
    borderRadius:8, padding:'10px 14px', color:'#e2e8f0', fontSize:13,
    outline:'none', fontFamily:'inherit',
  },
  previewCard: {
    background:'rgba(15,23,42,0.8)', border:'1px solid rgba(100,116,139,0.15)',
    borderRadius:12, padding:'20px 24px',
  },
  previewHeader: { display:'flex', alignItems:'center', gap:10, marginBottom:16 },
  previewContent: { display:'flex', flexDirection:'column', gap:10 },
  previewItem: {
    display:'flex', justifyContent:'space-between', alignItems:'flex-start',
    padding:'10px 14px', background:'rgba(2,8,16,0.4)', borderRadius:8,
  },
  previewLabel: { color:'#475569', fontSize:12 },
  previewValue: { color:'#cbd5e1', fontSize:12, textAlign:'right', maxWidth:'60%' },
  generateBtn: {
    padding:'18px 24px',
    background:'linear-gradient(135deg, #00A86B 0%, #0ea5e9 100%)',
    border:'none', borderRadius:12,
    color:'white', fontSize:15, fontWeight:700, letterSpacing:3,
    boxShadow:'0 4px 24px rgba(0,168,107,0.4)',
    fontFamily:'monospace', width:'100%',
    transition:'transform 0.1s, box-shadow 0.2s',
  },
  infoNote: {
    display:'flex', gap:12, alignItems:'flex-start',
    background:'rgba(14,165,233,0.06)', border:'1px solid rgba(14,165,233,0.15)',
    borderRadius:10, padding:'14px 18px',
  },
};

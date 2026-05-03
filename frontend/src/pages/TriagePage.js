import React, { useState, useEffect } from 'react';
import { useLocation } from 'react-router-dom';
import {
  User,
  HeartPulse,
  ClipboardList,
  Loader2,
  Sparkles,
  Bot,
  Stethoscope,
  ListChecks,
  Search,
  TriangleAlert,
  Link2,
  Circle,
  Check,
} from 'lucide-react';
import { patientsAPI, triageAPI } from '../services/api';
import toast from 'react-hot-toast';

const URGENCY_CONFIG = {
  critico: { color:'#ef4444', bg:'rgba(239,68,68,0.1)', label:'CRÍTICO', border:'#ef4444' },
  alto:    { color:'#f97316', bg:'rgba(249,115,22,0.1)', label:'ALTO',    border:'#f97316' },
  moderado:{ color:'#eab308', bg:'rgba(234,179,8,0.1)', label:'MODERADO',border:'#eab308' },
  bajo:    { color:'#22c55e', bg:'rgba(34,197,94,0.1)', label:'BAJO',    border:'#22c55e' },
};

function Input({ label, type='text', value, onChange, placeholder, required, min, max, step }) {
  return (
    <div style={{ display:'flex', flexDirection:'column', gap:6 }}>
      <label style={styles.label}>{label}{required && <span style={{color:'#ef4444'}}> *</span>}</label>
      <input
        type={type}
        value={value}
        onChange={e => onChange(e.target.value)}
        placeholder={placeholder}
        required={required}
        min={min} max={max} step={step}
        style={styles.input}
      />
    </div>
  );
}

function VitalInput({ label, value, onChange, unit, placeholder, min, max, warning }) {
  const isWarning = warning && value && parseFloat(value) !== 0;
  return (
    <div style={{ display:'flex', flexDirection:'column', gap:6 }}>
      <label style={styles.label}>{label}</label>
      <div style={{ display:'flex', alignItems:'center', gap:8 }}>
        <input
          type="number"
          value={value}
          onChange={e => onChange(e.target.value)}
          placeholder={placeholder}
          min={min} max={max}
          style={{
            ...styles.input,
            flex:1,
            borderColor: isWarning ? 'rgba(239,68,68,0.5)' : undefined,
          }}
        />
        {unit && <span style={{ color:'#475569', fontSize:12, minWidth:32 }}>{unit}</span>}
      </div>
      {isWarning && <span style={{ color:'#f97316', fontSize:10 }}>{warning}</span>}
    </div>
  );
}

export default function TriagePage() {
  const location = useLocation();
  const [patients, setPatients] = useState([]);
  const [patientSearch, setPatientSearch] = useState('');
  const [selectedPatient, setSelectedPatient] = useState(null);
  const [newPatientMode, setNewPatientMode] = useState(false);

  useEffect(() => {
    if (location.state?.patient) {
      setSelectedPatient(location.state.patient);
      setNewPatientMode(false);
    }
  }, [location.state]);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const [newPatient, setNewPatient] = useState({
    full_name:'', birth_date:'', gender:'', phone:'', email:'', 
    address:'', blood_type:'', allergies:'', chronic_conditions:'', dni:''
  });

  const [vitals, setVitals] = useState({
    bp_systolic:'', bp_diastolic:'', heart_rate:'', temperature:'',
    oxygen_saturation:'', respiratory_rate:'', weight:'', height:'', pain_scale:''
  });
  const [symptoms, setSymptoms] = useState('');
  const [duration, setDuration] = useState('');
  const [history, setHistory] = useState('');

  useEffect(() => {
    const load = async () => {
      try {
        const res = await patientsAPI.list({ q: patientSearch, limit: 20 });
        setPatients(res.data.items || []);
      } catch {}
    };
    load();
  }, [patientSearch]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!selectedPatient && !newPatientMode) {
      toast.error('Seleccione o registre un paciente');
      return;
    }
    if (!symptoms.trim()) {
      toast.error('Ingrese los síntomas principales');
      return;
    }

    setLoading(true);
    setResult(null);

    try {
      let patientId = selectedPatient?.id;

      if (newPatientMode) {
        const patRes = await patientsAPI.create({
          ...newPatient,
          birth_date: newPatient.birth_date ? new Date(newPatient.birth_date).toISOString() : null,
        });
        patientId = patRes.data.id;
        toast.success('Paciente registrado');
      }

      const triagePayload = {
        patient_id: patientId,
        main_symptoms: symptoms,
        symptom_duration: duration || undefined,
        symptom_history: history || undefined,
        vitals: {
          bp_systolic: vitals.bp_systolic ? parseInt(vitals.bp_systolic) : null,
          bp_diastolic: vitals.bp_diastolic ? parseInt(vitals.bp_diastolic) : null,
          heart_rate: vitals.heart_rate ? parseInt(vitals.heart_rate) : null,
          temperature: vitals.temperature ? parseFloat(vitals.temperature) : null,
          oxygen_saturation: vitals.oxygen_saturation ? parseFloat(vitals.oxygen_saturation) : null,
          respiratory_rate: vitals.respiratory_rate ? parseInt(vitals.respiratory_rate) : null,
          weight: vitals.weight ? parseFloat(vitals.weight) : null,
          height: vitals.height ? parseFloat(vitals.height) : null,
          pain_scale: vitals.pain_scale ? parseInt(vitals.pain_scale) : null,
        }
      };

      const res = await triageAPI.create(triagePayload);
      setResult(res.data);
      toast.success('Triaje evaluado y guardado correctamente');

      // Reset form
      setVitals({ bp_systolic:'', bp_diastolic:'', heart_rate:'', temperature:'',
                  oxygen_saturation:'', respiratory_rate:'', weight:'', height:'', pain_scale:'' });
      setSymptoms('');
      setDuration('');
      setHistory('');
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Error al procesar el triaje');
    } finally {
      setLoading(false);
    }
  };

  const cfg = result ? URGENCY_CONFIG[result.urgency_level] : null;

  return (
    <div style={styles.page}>
      <div style={styles.header}>
        <h1 style={styles.pageTitle}>Nuevo Triaje</h1>
        <p style={styles.pageSubtitle}>Evaluación clínica asistida por IA</p>
      </div>

      <div style={styles.layout}>
        {/* FORM */}
        <div style={{ flex: 2 }}>
          <form onSubmit={handleSubmit}>
            {/* Patient Selection */}
            <div style={styles.section}>
              <div style={styles.sectionHeader}>
                <span style={styles.sectionIcon}><User size={18} strokeWidth={1.75} aria-hidden /></span>
                <h3 style={styles.sectionTitle}>Paciente</h3>
              </div>
              <div style={styles.tabRow}>
                <button type="button" style={{ ...styles.tab, ...(newPatientMode ? {} : styles.tabActive) }}
                  onClick={() => setNewPatientMode(false)}>
                  Paciente Existente
                </button>
                <button type="button" style={{ ...styles.tab, ...(newPatientMode ? styles.tabActive : {}) }}
                  onClick={() => setNewPatientMode(true)}>
                  + Nuevo Paciente
                </button>
              </div>

              {!newPatientMode ? (
                <div>
                  <input
                    type="text"
                    placeholder="Buscar por nombre o DNI..."
                    value={patientSearch}
                    onChange={e => setPatientSearch(e.target.value)}
                    style={{ ...styles.input, marginBottom:8 }}
                  />
                  <div style={styles.patientList}>
                    {patients.map(p => (
                      <div key={p.id}
                        style={{
                          ...styles.patientItem,
                          ...(selectedPatient?.id === p.id ? styles.patientItemSelected : {})
                        }}
                        onClick={() => setSelectedPatient(p)}>
                        <div>
                          <span style={styles.patientName}>{p.full_name}</span>
                          {p.dni && <span style={styles.patientDni}> · DNI: {p.dni}</span>}
                        </div>
                        <div style={styles.patientMeta}>
                          {p.birth_date && <span>
                            {Math.floor((new Date() - new Date(p.birth_date)) / (365.25*24*60*60*1000))} años
                          </span>}
                          <span>{p.triage_count || 0} triajes</span>
                        </div>
                      </div>
                    ))}
                    {patients.length === 0 && (
                      <div style={styles.emptyPatients}>No se encontraron pacientes</div>
                    )}
                  </div>
                  {selectedPatient && (
                    <div style={styles.selectedBadge}>
                      <Check size={14} aria-hidden style={{ flexShrink: 0 }} />
                      <span>Paciente seleccionado: <strong>{selectedPatient.full_name}</strong></span>
                    </div>
                  )}
                </div>
              ) : (
                <div style={styles.grid2}>
                  {[
                    { label:'Nombre Completo', key:'full_name', required:true },
                    { label:'DNI', key:'dni' },
                    { label:'Fecha de Nacimiento', key:'birth_date', type:'date' },
                    { label:'Teléfono', key:'phone' },
                    { label:'Email', key:'email', type:'email' },
                    { label:'Dirección', key:'address' },
                  ].map(f => (
                    <Input key={f.key} {...f} value={newPatient[f.key]}
                      onChange={v => setNewPatient({ ...newPatient, [f.key]: v })} />
                  ))}
                  <div style={{ display:'flex', flexDirection:'column', gap:6 }}>
                    <label style={styles.label}>Género</label>
                    <select value={newPatient.gender}
                      onChange={e => setNewPatient({ ...newPatient, gender: e.target.value })}
                      style={styles.input}>
                      <option value="">Seleccionar...</option>
                      <option value="masculino">Masculino</option>
                      <option value="femenino">Femenino</option>
                      <option value="otro">Otro</option>
                    </select>
                  </div>
                  <div style={{ display:'flex', flexDirection:'column', gap:6 }}>
                    <label style={styles.label}>Grupo Sanguíneo</label>
                    <select value={newPatient.blood_type}
                      onChange={e => setNewPatient({ ...newPatient, blood_type: e.target.value })}
                      style={styles.input}>
                      <option value="">—</option>
                      {['A+','A-','B+','B-','AB+','AB-','O+','O-'].map(t => (
                        <option key={t} value={t}>{t}</option>
                      ))}
                    </select>
                  </div>
                  <div style={{ gridColumn:'1/-1', display:'flex', flexDirection:'column', gap:6 }}>
                    <label style={styles.label}>Alergias conocidas</label>
                    <textarea value={newPatient.allergies}
                      onChange={e => setNewPatient({ ...newPatient, allergies: e.target.value })}
                      rows={2} style={{ ...styles.input, resize:'vertical' }} />
                  </div>
                  <div style={{ gridColumn:'1/-1', display:'flex', flexDirection:'column', gap:6 }}>
                    <label style={styles.label}>Condiciones crónicas</label>
                    <textarea value={newPatient.chronic_conditions}
                      onChange={e => setNewPatient({ ...newPatient, chronic_conditions: e.target.value })}
                      rows={2} style={{ ...styles.input, resize:'vertical' }} />
                  </div>
                </div>
              )}
            </div>

            {/* Vital Signs */}
            <div style={styles.section}>
              <div style={styles.sectionHeader}>
                <span style={styles.sectionIcon}><HeartPulse size={18} strokeWidth={1.75} aria-hidden /></span>
                <h3 style={styles.sectionTitle}>Signos Vitales</h3>
              </div>
              <div style={styles.grid3}>
                <VitalInput label="Presión Sistólica" value={vitals.bp_systolic}
                  onChange={v => setVitals({...vitals, bp_systolic:v})} unit="mmHg"
                  placeholder="120" min={40} max={300}
                  warning={vitals.bp_systolic > 180 ? 'Hipertensión severa' : 
                           vitals.bp_systolic < 80 && vitals.bp_systolic ? 'Hipotensión' : null} />
                <VitalInput label="Presión Diastólica" value={vitals.bp_diastolic}
                  onChange={v => setVitals({...vitals, bp_diastolic:v})} unit="mmHg" placeholder="80" />
                <VitalInput label="Frecuencia Cardíaca" value={vitals.heart_rate}
                  onChange={v => setVitals({...vitals, heart_rate:v})} unit="lpm" placeholder="72"
                  warning={vitals.heart_rate > 140 ? 'Taquicardia severa' :
                           vitals.heart_rate < 50 && vitals.heart_rate ? 'Bradicardia' : null} />
                <VitalInput label="Temperatura" value={vitals.temperature}
                  onChange={v => setVitals({...vitals, temperature:v})} unit="°C" placeholder="37.0"
                  step="0.1"
                  warning={vitals.temperature > 39.5 ? 'Fiebre alta' :
                           vitals.temperature < 35 && vitals.temperature ? 'Hipotermia' : null} />
                <VitalInput label="Saturación O₂" value={vitals.oxygen_saturation}
                  onChange={v => setVitals({...vitals, oxygen_saturation:v})} unit="%" placeholder="98"
                  warning={vitals.oxygen_saturation < 90 && vitals.oxygen_saturation ? 'SatO2 crítica' : null} />
                <VitalInput label="Frec. Respiratoria" value={vitals.respiratory_rate}
                  onChange={v => setVitals({...vitals, respiratory_rate:v})} unit="rpm" placeholder="16" />
                <VitalInput label="Peso" value={vitals.weight}
                  onChange={v => setVitals({...vitals, weight:v})} unit="kg" placeholder="70" />
                <VitalInput label="Talla" value={vitals.height}
                  onChange={v => setVitals({...vitals, height:v})} unit="cm" placeholder="170" />
                <VitalInput label="Escala de Dolor (0-10)" value={vitals.pain_scale}
                  onChange={v => setVitals({...vitals, pain_scale:v})} unit="/10" placeholder="0" min={0} max={10} />
              </div>
            </div>

            {/* Clinical Evaluation */}
            <div style={styles.section}>
              <div style={styles.sectionHeader}>
                <span style={styles.sectionIcon}><ClipboardList size={18} strokeWidth={1.75} aria-hidden /></span>
                <h3 style={styles.sectionTitle}>Evaluación Clínica</h3>
              </div>
              <div style={{ display:'flex', flexDirection:'column', gap:16 }}>
                <div style={{ display:'flex', flexDirection:'column', gap:6 }}>
                  <label style={styles.label}>
                    SÍNTOMAS PRINCIPALES <span style={{color:'#ef4444'}}>*</span>
                  </label>
                  <textarea
                    value={symptoms}
                    onChange={e => setSymptoms(e.target.value)}
                    required
                    rows={3}
                    placeholder="Ej: Dolor torácico opresivo irradiado a brazo izquierdo, diaforesis, disnea de esfuerzo..."
                    style={{ ...styles.input, resize:'vertical' }}
                  />
                </div>
                <div style={styles.grid2}>
                  <div style={{ display:'flex', flexDirection:'column', gap:6 }}>
                    <label style={styles.label}>DURACIÓN DE SÍNTOMAS</label>
                    <input type="text" value={duration} onChange={e => setDuration(e.target.value)}
                      placeholder="Ej: 2 horas, desde ayer" style={styles.input} />
                  </div>
                  <div style={{ display:'flex', flexDirection:'column', gap:6 }}>
                    <label style={styles.label}>ANTECEDENTES RELEVANTES</label>
                    <input type="text" value={history} onChange={e => setHistory(e.target.value)}
                      placeholder="Ej: HTA, DM2, cirugías previas..." style={styles.input} />
                  </div>
                </div>
              </div>
            </div>

            <button type="submit" disabled={loading} style={{
              ...styles.submitBtn,
              opacity: loading ? 0.7 : 1,
              cursor: loading ? 'not-allowed' : 'pointer',
            }}>
              {loading ? (
                <span style={{ display: 'inline-flex', alignItems: 'center', justifyContent: 'center', gap: 10 }}>
                  <Loader2 size={18} style={{ animation: 'spin 1s linear infinite' }} aria-hidden />
                  EVALUANDO CON IA...
                </span>
              ) : (
                <span style={{ display: 'inline-flex', alignItems: 'center', justifyContent: 'center', gap: 10 }}>
                  <Sparkles size={18} aria-hidden />
                  EVALUAR CON IA Y GUARDAR
                </span>
              )}
            </button>
          </form>
        </div>

        {/* RESULT PANEL */}
        <div style={{ flex:1, minWidth:300 }}>
          <div style={styles.resultPanel}>
            <div style={styles.resultHeader}>
              <span>RESULTADO IA</span>
              <Bot size={20} strokeWidth={1.5} style={{ opacity: 0.85 }} aria-hidden />
            </div>

            {!result && !loading && (
              <div style={styles.resultEmpty}>
                <Stethoscope size={48} strokeWidth={1.25} style={{ marginBottom:16, opacity:0.35, color:'#64748b' }} aria-hidden />
                <p style={{ color:'#475569', fontSize:13, textAlign:'center', lineHeight:1.6 }}>
                  Complete el formulario y presione "Evaluar con IA" para obtener la evaluación clínica.
                </p>
              </div>
            )}

            {loading && (
              <div style={styles.resultEmpty}>
                <Loader2 size={32} style={{ marginBottom:16, color:'#4ade80', animation:'spin 1s linear infinite' }} aria-hidden />
                <p style={{ color:'#4ade80', fontSize:13, textAlign:'center', fontFamily:'monospace' }}>
                  Consultando IA clínica...
                </p>
              </div>
            )}

            {result && cfg && (
              <div>
                {/* Urgency badge */}
                <div style={{
                  background: cfg.bg,
                  border: `2px solid ${cfg.border}44`,
                  borderRadius: 12,
                  padding: '20px',
                  textAlign: 'center',
                  marginBottom: 16,
                }}>
                  <div style={{ display:'flex', justifyContent:'center', marginBottom: 8 }}>
                    <Circle size={44} fill={cfg.color} stroke={cfg.color} strokeWidth={1} aria-hidden />
                  </div>
                  <div style={{ color: cfg.color, fontSize: 28, fontWeight: 800, letterSpacing: 4 }}>
                    {cfg.label}
                  </div>
                  <div style={{ color: '#64748b', fontSize: 11, marginTop: 4 }}>NIVEL DE URGENCIA</div>
                  {result.ai_confidence && (
                    <div style={{ color:'#4ade80', fontSize:11, marginTop:8 }}>
                      Confianza IA: {(result.ai_confidence * 100).toFixed(0)}%
                    </div>
                  )}
                </div>

                {/* Conduct */}
                <div style={styles.resultBlock}>
                  <div style={{ ...styles.resultBlockTitle, display:'flex', alignItems:'center', gap:8 }}>
                    <ListChecks size={14} aria-hidden /> Conducta Sugerida
                  </div>
                  <p style={{ color:'#cbd5e1', fontSize:13, lineHeight:1.7, margin:0 }}>
                    {result.ai_suggested_conduct}
                  </p>
                </div>

                {/* Differential */}
                {result.ai_differential_diagnosis?.length > 0 && (
                  <div style={styles.resultBlock}>
                    <div style={{ ...styles.resultBlockTitle, display:'flex', alignItems:'center', gap:8 }}>
                      <Search size={14} aria-hidden /> Diagnósticos Diferenciales
                    </div>
                    <ul style={{ margin:0, paddingLeft:16 }}>
                      {result.ai_differential_diagnosis.map((d, i) => (
                        <li key={i} style={{ color:'#94a3b8', fontSize:13, marginBottom:4, lineHeight:1.5 }}>
                          {d}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {/* Alerts */}
                {result.alert_sent && (
                  <div style={{ ...styles.alertSent, display:'flex', alignItems:'center', gap:8 }}>
                    <TriangleAlert size={16} aria-hidden /> Alerta enviada al equipo médico
                  </div>
                )}
                {result.hce_synced && (
                  <div style={{ ...styles.hceSynced, display:'flex', alignItems:'center', gap:8 }}>
                    <Link2 size={16} aria-hidden /> Sincronizado con HCE
                    {result.hce_encounter_id && <span> · {result.hce_encounter_id}</span>}
                  </div>
                )}

                <div style={{ color:'#475569', fontSize:10, marginTop:16, fontFamily:'monospace' }}>
                  ID Triaje: #{result.id} · {new Date(result.created_at).toLocaleString('es-PE')}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

const styles = {
  page: { display:'flex', flexDirection:'column', gap:20 },
  header: { marginBottom:4 },
  pageTitle: { color:'#f8fafc', fontSize:24, fontWeight:700, margin:0 },
  pageSubtitle: { color:'#64748b', fontSize:13, margin:'4px 0 0' },
  layout: { display:'flex', gap:20, alignItems:'flex-start', flexWrap:'wrap' },
  section: {
    background:'rgba(15,23,42,0.8)',
    border:'1px solid rgba(100,116,139,0.15)',
    borderRadius:12, padding:'20px 24px', marginBottom:16,
  },
  sectionHeader: { display:'flex', alignItems:'center', gap:10, marginBottom:16 },
  sectionIcon: { display:'flex', alignItems:'center', color:'#4ade80' },
  sectionTitle: { color:'#e2e8f0', fontSize:14, fontWeight:600, margin:0 },
  label: { color:'#64748b', fontSize:10, letterSpacing:2, textTransform:'uppercase', fontWeight:600 },
  input: {
    background:'rgba(2,8,16,0.8)',
    border:'1px solid rgba(100,116,139,0.3)',
    borderRadius:8, padding:'10px 14px',
    color:'#e2e8f0', fontSize:13,
    width:'100%', boxSizing:'border-box', outline:'none',
    fontFamily:'inherit',
  },
  grid2: { display:'grid', gridTemplateColumns:'1fr 1fr', gap:16 },
  grid3: { display:'grid', gridTemplateColumns:'repeat(3, 1fr)', gap:16 },
  tabRow: { display:'flex', gap:8, marginBottom:16 },
  tab: {
    padding:'8px 16px', borderRadius:8,
    border:'1px solid rgba(100,116,139,0.2)',
    background:'transparent', color:'#64748b',
    cursor:'pointer', fontSize:12,
  },
  tabActive: {
    background:'rgba(0,168,107,0.15)',
    border:'1px solid rgba(0,168,107,0.3)',
    color:'#4ade80',
  },
  patientList: {
    maxHeight:200, overflowY:'auto',
    border:'1px solid rgba(100,116,139,0.15)',
    borderRadius:8, marginBottom:8,
  },
  patientItem: {
    padding:'10px 14px', cursor:'pointer',
    borderBottom:'1px solid rgba(100,116,139,0.1)',
    transition:'background 0.1s',
  },
  patientItemSelected: { background:'rgba(0,168,107,0.1)', borderLeft:'3px solid #00A86B' },
  patientName: { color:'#e2e8f0', fontSize:13, fontWeight:500 },
  patientDni: { color:'#64748b', fontSize:12 },
  patientMeta: { display:'flex', gap:12, color:'#475569', fontSize:11, marginTop:3 },
  emptyPatients: { color:'#475569', fontSize:13, padding:'16px', textAlign:'center' },
  selectedBadge: {
    padding:'8px 14px', background:'rgba(0,168,107,0.1)',
    border:'1px solid rgba(0,168,107,0.25)', borderRadius:8,
    color:'#4ade80', fontSize:12,
    display:'flex', alignItems:'center', gap:6,
  },
  submitBtn: {
    width:'100%', padding:'16px 24px',
    background:'linear-gradient(135deg, #00A86B, #0ea5e9)',
    border:'none', borderRadius:10,
    color:'white', fontSize:14, fontWeight:700, letterSpacing:2,
    boxShadow:'0 4px 20px rgba(0,168,107,0.35)',
    fontFamily:'monospace',
  },
  resultPanel: {
    background:'rgba(15,23,42,0.9)',
    border:'1px solid rgba(100,116,139,0.2)',
    borderRadius:12, padding:'20px',
    position:'sticky', top:80,
  },
  resultHeader: {
    display:'flex', justifyContent:'space-between', alignItems:'center',
    color:'#64748b', fontSize:10, letterSpacing:3, textTransform:'uppercase',
    marginBottom:20, fontFamily:'monospace',
  },
  resultEmpty: {
    display:'flex', flexDirection:'column', alignItems:'center',
    justifyContent:'center', padding:'40px 20px',
  },
  resultBlock: {
    background:'rgba(2,8,16,0.6)',
    border:'1px solid rgba(100,116,139,0.15)',
    borderRadius:8, padding:'14px', marginBottom:12,
  },
  resultBlockTitle: {
    color:'#64748b', fontSize:11, letterSpacing:2, marginBottom:8, textTransform:'uppercase',
  },
  alertSent: {
    padding:'8px 12px', background:'rgba(239,68,68,0.1)',
    border:'1px solid rgba(239,68,68,0.3)', borderRadius:8,
    color:'#fca5a5', fontSize:12, marginBottom:8,
  },
  hceSynced: {
    padding:'8px 12px', background:'rgba(0,168,107,0.1)',
    border:'1px solid rgba(0,168,107,0.3)', borderRadius:8,
    color:'#4ade80', fontSize:12, marginBottom:8,
  },
};

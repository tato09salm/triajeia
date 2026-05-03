import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Search,
  Users,
  TriangleAlert,
  Phone,
  Mail,
  PencilLine,
  UserPlus,
  X,
  Check,
  Plus,
  Download,
  Stethoscope,
  ClipboardList,
} from 'lucide-react';
import { patientsAPI, reportsAPI } from '../services/api';
import toast from 'react-hot-toast';

export default function PatientsPage() {
  const navigate = useNavigate();
  const [patients, setPatients] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [selected, setSelected] = useState(null);
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState({
    full_name:'', dni:'', birth_date:'', gender:'', phone:'',
    email:'', address:'', blood_type:'', allergies:'', chronic_conditions:''
  });
  const [saving, setSaving] = useState(false);
  const [exporting, setExporting] = useState(false);

  const load = async (q = '', p = 1) => {
    try {
      setLoading(true);
      const res = await patientsAPI.list({ q, skip: (p - 1) * 10, limit: 10 });
      setPatients(res.data.items);
      setTotal(res.data.total);
    } catch { toast.error('Error cargando pacientes'); }
    finally { setLoading(false); }
  };

  useEffect(() => { 
    setPage(1);
    load(search, 1); 
  }, [search]);

  const handlePageChange = (newPage) => {
    setPage(newPage);
    load(search, newPage);
  };

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    try {
      const payload = {
        ...formData,
        birth_date: formData.birth_date ? new Date(formData.birth_date).toISOString() : null,
      };
      if (selected) {
        await patientsAPI.update(selected.id, payload);
        toast.success('Paciente actualizado');
      } else {
        await patientsAPI.create(payload);
        toast.success('Paciente registrado');
      }
      setShowForm(false);
      setSelected(null);
      load(search);
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Error al guardar');
    } finally { setSaving(false); }
  };

  const handleExportPDF = async () => {
    setExporting(true);
    try {
      await reportsAPI.exportPatientsPDF();
      toast.success('Listado de pacientes exportado a PDF');
    } catch {
      toast.error('Error al exportar PDF');
    } finally {
      setExporting(false);
    }
  };

  const openNew = () => {
    setSelected(null);
    setFormData({ full_name:'', dni:'', birth_date:'', gender:'', phone:'',
                  email:'', address:'', blood_type:'', allergies:'', chronic_conditions:'' });
    setShowForm(true);
  };

  const openEdit = (p) => {
    setSelected(p);
    setFormData({
      full_name: p.full_name || '',
      dni: p.dni || '',
      birth_date: p.birth_date ? p.birth_date.slice(0, 10) : '',
      gender: p.gender || '',
      phone: p.phone || '',
      email: p.email || '',
      address: p.address || '',
      blood_type: p.blood_type || '',
      allergies: p.allergies || '',
      chronic_conditions: p.chronic_conditions || '',
    });
    setShowForm(true);
  };

  const calcAge = (birth) => {
    if (!birth) return '—';
    return Math.floor((new Date() - new Date(birth)) / (365.25 * 24 * 60 * 60 * 1000)) + ' años';
  };

  const BLOOD_COLORS = { 'A+':'#ef4444','A-':'#f97316','B+':'#3b82f6','B-':'#8b5cf6',
                          'AB+':'#ec4899','AB-':'#06b6d4','O+':'#22c55e','O-':'#eab308' };

  return (
    <div style={styles.page}>
      {/* Header */}
      <div style={styles.header}>
        <div>
          <h1 style={styles.pageTitle}>Pacientes</h1>
          <p style={styles.pageSubtitle}>{patients.length} pacientes registrados</p>
        </div>
        <div style={{ display: 'flex', gap: 12 }}>
          <button 
            type="button" 
            style={{ ...styles.exportBtn, ...styles.btnWithIcon }} 
            onClick={handleExportPDF}
            disabled={exporting}
          >
            <Download size={16} aria-hidden /> {exporting ? 'Exportando...' : 'Exportar PDF'}
          </button>
          <button type="button" style={{ ...styles.primaryBtn, ...styles.btnWithIcon }} onClick={openNew}>
            <Plus size={16} aria-hidden /> Nuevo Paciente
          </button>
        </div>
      </div>

      {/* Search */}
      <div style={styles.searchBar}>
        <span style={styles.searchIcon}><Search size={18} aria-hidden /></span>
        <input
          type="text"
          placeholder="Buscar por nombre, DNI..."
          value={search}
          onChange={e => setSearch(e.target.value)}
          style={styles.searchInput}
        />
      </div>

      {/* Table */}
      <div style={styles.tableCard}>
        {loading ? (
          <div style={styles.emptyState}>Cargando pacientes...</div>
        ) : patients.length === 0 ? (
          <div style={styles.emptyState}>
            <div style={{ display:'flex', justifyContent:'center', marginBottom:12, color:'#475569' }}>
              <Users size={40} strokeWidth={1.25} aria-hidden />
            </div>
            <div>No se encontraron pacientes</div>
          </div>
        ) : (
          <table style={styles.table}>
            <thead>
              <tr>
                {['Paciente', 'DNI', 'Edad', 'Género', 'Contacto', 'Tipo Sangre', 'Triajes', 'Acciones'].map(h => (
                  <th key={h} style={styles.th}>{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {patients.map((p, i) => (
                <tr key={p.id} style={{ background: i % 2 === 0 ? 'rgba(15,23,42,0.5)' : 'transparent' }}>
                  <td style={styles.td}>
                    <div style={{ display:'flex', alignItems:'center', gap:10 }}>
                      <div style={styles.avatar}>{p.full_name.charAt(0).toUpperCase()}</div>
                      <div>
                        <div style={{ color:'#e2e8f0', fontWeight:500, fontSize:13 }}>{p.full_name}</div>
                        {p.chronic_conditions && (
                          <div style={{ color:'#f97316', fontSize:10, display:'flex', alignItems:'center', gap:4 }}>
                            <TriangleAlert size={12} aria-hidden /> {p.chronic_conditions.slice(0,30)}...
                          </div>
                        )}
                      </div>
                    </div>
                  </td>
                  <td style={{ ...styles.td, fontFamily:'monospace', color:'#64748b' }}>{p.dni || '—'}</td>
                  <td style={styles.td}>{calcAge(p.birth_date)}</td>
                  <td style={styles.td}>
                    <span style={{ color:'#94a3b8', fontSize:12, textTransform:'capitalize' }}>{p.gender || '—'}</span>
                  </td>
                  <td style={styles.td}>
                    <div style={{ fontSize:12, color:'#64748b' }}>
                      {p.phone && (
                        <div style={{ display:'flex', alignItems:'center', gap:6 }}>
                          <Phone size={12} aria-hidden /> {p.phone}
                        </div>
                      )}
                      {p.email && (
                        <div style={{ display:'flex', alignItems:'center', gap:6 }}>
                          <Mail size={12} aria-hidden /> {p.email.slice(0,20)}
                        </div>
                      )}
                      {!p.phone && !p.email && '—'}
                    </div>
                  </td>
                  <td style={styles.td}>
                    {p.blood_type ? (
                      <span style={{
                        padding:'2px 10px', borderRadius:12, fontSize:12, fontWeight:700,
                        background: `${BLOOD_COLORS[p.blood_type] || '#666'}22`,
                        color: BLOOD_COLORS[p.blood_type] || '#666',
                        border: `1px solid ${BLOOD_COLORS[p.blood_type] || '#666'}44`,
                      }}>{p.blood_type}</span>
                    ) : '—'}
                  </td>
                  <td style={{ ...styles.td, textAlign:'center' }}>
                    <span style={styles.triageBadge}>{p.triage_count || 0}</span>
                  </td>
                  <td style={styles.td}>
                    <div style={{ display:'flex', gap:6 }}>
                      <button type="button" style={{ ...styles.editBtn, ...styles.btnWithIconSm }} onClick={() => openEdit(p)}>
                        <PencilLine size={12} aria-hidden />
                      </button>
                      <button type="button" style={{ ...styles.triageBtn, ...styles.btnWithIconSm }} 
                        onClick={() => navigate('/triaje', { state: { patient: p } })} title="Nuevo Triaje">
                        <Stethoscope size={12} aria-hidden /> Triaje
                      </button>
                      <button type="button" style={{ ...styles.historyBtn, ...styles.btnWithIconSm }} 
                        onClick={() => navigate('/historial', { state: { patientId: p.id, patientName: p.full_name } })} title="Ver Historial">
                        <ClipboardList size={12} aria-hidden />
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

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
            Página {page} de {Math.ceil(total / 10)}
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

      {/* MODAL */}
      {showForm && (
        <div style={styles.modalOverlay} onClick={() => setShowForm(false)}>
          <div style={styles.modal} onClick={e => e.stopPropagation()}>
            <div style={styles.modalHeader}>
              <h3 style={{ ...styles.modalTitle, display:'flex', alignItems:'center', gap:10 }}>
                {selected ? (
                  <><PencilLine size={18} aria-hidden /> Editar Paciente</>
                ) : (
                  <><UserPlus size={18} aria-hidden /> Nuevo Paciente</>
                )}
              </h3>
              <button type="button" style={styles.closeBtn} onClick={() => setShowForm(false)} aria-label="Cerrar">
                <X size={20} aria-hidden />
              </button>
            </div>
            <form onSubmit={handleSave}>
              <div style={styles.formGrid}>
                {[
                  { label:'Nombre Completo *', key:'full_name', required:true, span:2 },
                  { label:'DNI', key:'dni' },
                  { label:'Teléfono', key:'phone' },
                  { label:'Email', key:'email', type:'email' },
                  { label:'Fecha de Nacimiento', key:'birth_date', type:'date' },
                  { label:'Dirección', key:'address', span:2 },
                ].map(f => (
                  <div key={f.key} style={{ gridColumn: f.span ? `span ${f.span}` : 'span 1', display:'flex', flexDirection:'column', gap:6 }}>
                    <label style={styles.label}>{f.label}</label>
                    <input type={f.type || 'text'} required={f.required}
                      value={formData[f.key]}
                      onChange={e => setFormData({ ...formData, [f.key]: e.target.value })}
                      style={styles.input} />
                  </div>
                ))}
                <div style={{ display:'flex', flexDirection:'column', gap:6 }}>
                  <label style={styles.label}>Género</label>
                  <select value={formData.gender}
                    onChange={e => setFormData({ ...formData, gender: e.target.value })}
                    style={styles.input}>
                    <option value="">Seleccionar</option>
                    <option value="masculino">Masculino</option>
                    <option value="femenino">Femenino</option>
                    <option value="otro">Otro</option>
                  </select>
                </div>
                <div style={{ display:'flex', flexDirection:'column', gap:6 }}>
                  <label style={styles.label}>Tipo de Sangre</label>
                  <select value={formData.blood_type}
                    onChange={e => setFormData({ ...formData, blood_type: e.target.value })}
                    style={styles.input}>
                    <option value="">—</option>
                    {['A+','A-','B+','B-','AB+','AB-','O+','O-'].map(t => (
                      <option key={t} value={t}>{t}</option>
                    ))}
                  </select>
                </div>
                <div style={{ gridColumn:'span 2', display:'flex', flexDirection:'column', gap:6 }}>
                  <label style={styles.label}>Alergias</label>
                  <textarea value={formData.allergies}
                    onChange={e => setFormData({ ...formData, allergies: e.target.value })}
                    rows={2} style={{ ...styles.input, resize:'vertical' }} />
                </div>
                <div style={{ gridColumn:'span 2', display:'flex', flexDirection:'column', gap:6 }}>
                  <label style={styles.label}>Condiciones Crónicas</label>
                  <textarea value={formData.chronic_conditions}
                    onChange={e => setFormData({ ...formData, chronic_conditions: e.target.value })}
                    rows={2} style={{ ...styles.input, resize:'vertical' }} />
                </div>
              </div>
              <div style={styles.modalActions}>
                <button type="button" style={styles.cancelBtn} onClick={() => setShowForm(false)}>Cancelar</button>
                <button type="submit" disabled={saving} style={{ ...styles.saveBtn, ...styles.btnWithIcon }}>
                  {saving ? 'Guardando...' : selected ? (
                    <><Check size={16} aria-hidden /> Actualizar</>
                  ) : (
                    <><Plus size={16} aria-hidden /> Registrar</>
                  )}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

const styles = {
  page: { display:'flex', flexDirection:'column', gap:20 },
  header: { display:'flex', justifyContent:'space-between', alignItems:'flex-start' },
  pageTitle: { color:'#f8fafc', fontSize:24, fontWeight:700, margin:0 },
  pageSubtitle: { color:'#64748b', fontSize:13, margin:'4px 0 0' },
  primaryBtn: {
    padding:'10px 20px', background:'linear-gradient(135deg, #00A86B, #0ea5e9)',
    border:'none', borderRadius:8, color:'white', fontSize:13, fontWeight:600, cursor:'pointer',
  },
  exportBtn: {
    padding:'10px 20px', background:'rgba(100,116,139,0.1)',
    border:'1px solid rgba(100,116,139,0.2)', borderRadius:8, color:'#e2e8f0', fontSize:13, fontWeight:600, cursor:'pointer',
  },
  btnWithIcon: {
    display:'inline-flex',
    alignItems:'center',
    justifyContent:'center',
    gap:8,
  },
  btnWithIconSm: {
    display:'inline-flex',
    alignItems:'center',
    gap:5,
  },
  searchBar: {
    display:'flex', alignItems:'center', gap:12,
    background:'rgba(15,23,42,0.8)', border:'1px solid rgba(100,116,139,0.2)',
    borderRadius:10, padding:'10px 16px',
  },
  searchIcon: { display:'flex', color:'#64748b', flexShrink:0 },
  searchInput: {
    flex:1, background:'transparent', border:'none',
    color:'#e2e8f0', fontSize:14, outline:'none', fontFamily:'inherit',
  },
  tableCard: {
    background:'rgba(15,23,42,0.8)', border:'1px solid rgba(100,116,139,0.15)',
    borderRadius:12, overflow:'hidden',
  },
  table: { width:'100%', borderCollapse:'collapse' },
  th: {
    padding:'12px 16px', textAlign:'left',
    color:'#475569', fontSize:10, letterSpacing:2, textTransform:'uppercase',
    background:'rgba(2,8,16,0.5)', borderBottom:'1px solid rgba(100,116,139,0.15)',
  },
  td: { padding:'12px 16px', color:'#94a3b8', fontSize:13, borderBottom:'1px solid rgba(100,116,139,0.08)' },
  avatar: {
    width:34, height:34, borderRadius:'50%',
    background:'linear-gradient(135deg, #0F4C81, #00A86B)',
    display:'flex', alignItems:'center', justifyContent:'center',
    color:'white', fontWeight:700, fontSize:14, flexShrink:0,
  },
  triageBadge: {
    display:'inline-flex', width:28, height:28, alignItems:'center', justifyContent:'center',
    background:'rgba(0,168,107,0.15)', borderRadius:'50%',
    color:'#4ade80', fontSize:12, fontFamily:'monospace', fontWeight:700,
  },
  editBtn: {
    padding:'5px 12px', background:'rgba(14,165,233,0.1)',
    border:'1px solid rgba(14,165,233,0.25)', borderRadius:6,
    color:'#38bdf8', fontSize:11, cursor:'pointer',
  },
  triageBtn: {
    padding:'5px 12px', background:'rgba(0,168,107,0.1)',
    border:'1px solid rgba(0,168,107,0.25)', borderRadius:6,
    color:'#4ade80', fontSize:11, cursor:'pointer',
  },
  historyBtn: {
    padding:'5px 12px', background:'rgba(148,163,184,0.1)',
    border:'1px solid rgba(148,163,184,0.25)', borderRadius:6,
    color:'#94a3b8', fontSize:11, cursor:'pointer',
  },
  emptyState: { color:'#475569', textAlign:'center', padding:'60px', fontSize:13 },
  modalOverlay: {
    position:'fixed', inset:0, background:'rgba(0,0,0,0.7)',
    backdropFilter:'blur(4px)', display:'flex', alignItems:'center', justifyContent:'center', zIndex:1000,
  },
  modal: {
    background:'#0f172a', border:'1px solid rgba(100,116,139,0.25)',
    borderRadius:16, padding:'28px', width:'600px', maxWidth:'95vw',
    maxHeight:'90vh', overflowY:'auto',
  },
  modalHeader: { display:'flex', justifyContent:'space-between', alignItems:'center', marginBottom:24 },
  modalTitle: { color:'#f8fafc', fontSize:16, fontWeight:600, margin:0 },
  closeBtn: {
    background:'none', border:'none', color:'#64748b', cursor:'pointer',
    display:'flex', alignItems:'center', justifyContent:'center', padding:4,
  },
  formGrid: { display:'grid', gridTemplateColumns:'1fr 1fr', gap:16, marginBottom:24 },
  label: { color:'#64748b', fontSize:10, letterSpacing:2, textTransform:'uppercase', fontWeight:600 },
  input: {
    background:'rgba(2,8,16,0.8)', border:'1px solid rgba(100,116,139,0.3)',
    borderRadius:8, padding:'10px 14px', color:'#e2e8f0', fontSize:13,
    width:'100%', boxSizing:'border-box', outline:'none', fontFamily:'inherit',
  },
  modalActions: { display:'flex', justifyContent:'flex-end', gap:12 },
  cancelBtn: {
    padding:'10px 20px', background:'rgba(100,116,139,0.15)',
    border:'1px solid rgba(100,116,139,0.2)', borderRadius:8,
    color:'#64748b', fontSize:13, cursor:'pointer',
  },
  saveBtn: {
    padding:'10px 24px', background:'linear-gradient(135deg, #00A86B, #0ea5e9)',
    border:'none', borderRadius:8, color:'white', fontSize:13, fontWeight:600, cursor:'pointer',
  },
  pagination: {
    display: 'flex', justifyContent: 'center', alignItems: 'center',
    gap: 20, marginTop: 20, paddingBottom: 10,
  },
  pageBtn: {
    padding: '8px 16px', background: 'rgba(100,116,139,0.1)',
    border: '1px solid rgba(100,116,139,0.2)', borderRadius: 8,
    color: '#e2e8f0', fontSize: 13, fontWeight: 600, cursor: 'pointer',
  },
  pageBtnDisabled: {
    padding: '8px 16px', background: 'rgba(100,116,139,0.05)',
    border: '1px solid rgba(100,116,139,0.1)', borderRadius: 8,
    color: '#475569', fontSize: 13, fontWeight: 600, cursor: 'not-allowed',
  },
  pageInfo: {
    color: '#64748b', fontSize: 13, fontWeight: 500,
  },
};

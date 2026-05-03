import axios from 'axios';

const API_BASE = '/api';

const api = axios.create({
  baseURL: API_BASE,
  headers: { 'Content-Type': 'application/json' },
  timeout: 30000,
});

// Auth interceptor
api.interceptors.request.use(config => {
  const token = localStorage.getItem('access_token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  res => res,
  err => {
    if (err.response?.status === 401) {
      localStorage.removeItem('access_token');
      window.location.href = '/login';
    }
    return Promise.reject(err);
  }
);

// AUTH
export const authAPI = {
  login: (username, password) => {
    const form = new FormData();
    form.append('username', username);
    form.append('password', password);
    return api.post('/auth/token', form, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
    });
  },
  me: () => api.get('/auth/me'),
};

// PATIENTS
export const patientsAPI = {
  list: (params) => api.get('/patients', { params }),
  get: (id) => api.get(`/patients/${id}`),
  create: (data) => api.post('/patients', data),
  update: (id, data) => api.put(`/patients/${id}`, data),
};

// TRIAGE
export const triageAPI = {
  create: (data) => api.post('/triages', data),
  list: (params) => api.get('/triages', { params }),
  get: (id) => api.get(`/triages/${id}`),
  update: (id, data) => api.patch(`/triages/${id}`, data),
};

// STATS
export const statsAPI = {
  operational: (params) => api.get('/stats/operational', { params }),
  management: (params) => api.get('/stats/management', { params }),
};

// REPORTS
export const reportsAPI = {
  generatePDF: async (type, dateFrom, dateTo) => {
    const response = await api.post('/reports/pdf', {
      report_type: type,
      date_from: dateFrom,
      date_to: dateTo,
    }, { responseType: 'blob' });
    
    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `reporte_${type}_${new Date().toISOString().slice(0,10)}.pdf`);
    document.body.appendChild(link);
    link.click();
    link.remove();
  },
  exportPatientsPDF: async () => {
    const response = await api.get('/reports/patients/pdf', { responseType: 'blob' });
    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `pacientes_${new Date().toISOString().slice(0,10)}.pdf`);
    document.body.appendChild(link);
    link.click();
    link.remove();
  },
  exportHistoryPDF: async (patientId = null) => {
    const params = patientId ? { patient_id: patientId } : {};
    const response = await api.get('/reports/history/pdf', { params, responseType: 'blob' });
    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `historial_triajes_${new Date().toISOString().slice(0,10)}.pdf`);
    document.body.appendChild(link);
    link.click();
    link.remove();
  }
};

export default api;

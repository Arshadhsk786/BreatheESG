import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

export const api = axios.create({
  baseURL: API_BASE_URL,
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Token ${token}`;
  }
  return config;
});

export const authService = {
  login: (credentials: any) => api.post('/auth/login/', credentials),
};

export const dataService = {
  getDataSources: () => api.get('/data-sources/'),
  uploadData: (formData: FormData) => api.post('/uploads/', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  }),
  getRecords: (params?: any) => api.get('/records/', { params }),
  submitReview: (recordId: string, action: string, notes?: string) => 
    api.post('/reviews/submit/', { record_id: recordId, action, notes }),
  getAuditLogs: () => api.get('/audit-logs/'),
};

import axios from 'axios';
import toast from 'react-hot-toast';

// Create axios instance with base configuration
const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000/api',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle errors
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    // Handle network errors gracefully
    if (error.code === 'ECONNREFUSED' || error.code === 'ERR_NETWORK' || error.message.includes('timeout')) {
      toast.error('Network error: Backend is not reachable');
      return Promise.reject(error);
    }
    return Promise.reject(error);
  }
);

// Auth API functions
export const authAPI = {
  login: (data) => api.post('/auth/login', data),
  signup: (data) => api.post('/auth/signup', data),
  register: (data) => api.post('/auth/signup', data),
  forgotPassword: (data) => api.post('/auth/forgot-password', data),
  resetPassword: (data) => api.post('/auth/reset-password', data),
  googleLogin: (token) => api.post('/auth/google', { token }),
  me: () => api.get('/auth/me'),
};

// Client API functions
export const clientsAPI = {
  getAll: (params = {}) => api.get('/clients', { params }),
  getById: (id) => api.get(`/clients/${id}`),
  create: (data) => api.post('/clients', data),
  update: (id, data) => api.put(`/clients/${id}`, data),
  delete: (id) => api.delete(`/clients/${id}`),
  getStats: () => api.get('/clients/stats'),
};

// Project API functions
export const projectsAPI = {
  getAll: (params = {}) => api.get('/projects', { params }),
  getById: (id) => api.get(`/projects/${id}`),
  create: (data) => api.post('/projects', data),
  update: (id, data) => api.put(`/projects/${id}`, data),
  delete: (id) => api.delete(`/projects/${id}`),
  addMilestone: (id, data) => api.post(`/projects/${id}/milestones`, data),
  addTask: (id, data) => api.post(`/projects/${id}/tasks`, data),
  getStats: () => api.get('/projects/stats'),
};

// Invoice API functions
export const invoicesAPI = {
  getAll: (params = {}) => api.get('/invoices', { params }),
  getById: (id) => api.get(`/invoices/${id}`),
  create: (data) => api.post('/invoices', data),
  update: (id, data) => api.put(`/invoices/${id}`, data),
  delete: (id) => api.delete(`/invoices/${id}`),
  markPaid: (id, data) => api.post(`/invoices/${id}/mark-paid`, data),
  send: (id) => api.post(`/invoices/${id}/send`),
  getStats: () => api.get('/invoices/stats'),
};

// Document API functions
export const documentsAPI = {
  getAll: (params = {}) => api.get('/documents', { params }),
  getById: (id) => api.get(`/documents/${id}`),
  create: (data) => api.post('/documents', data),
  update: (id, data) => api.put(`/documents/${id}`, data),
  delete: (id) => api.delete(`/documents/${id}`),
  generatePdf: (id) => api.post(`/documents/${id}/generate-pdf`),
  send: (id) => api.post(`/documents/${id}/send`),
};

// Event/Calendar API functions
export const eventsAPI = {
  getAll: (params = {}) => api.get('/events', { params }),
  getById: (id) => api.get(`/events/${id}`),
  create: (data) => api.post('/events', data),
  update: (id, data) => api.put(`/events/${id}`, data),
  delete: (id) => api.delete(`/events/${id}`),
  complete: (id) => api.post(`/events/${id}/complete`),
  getByRange: (start, end) => api.get('/events/range', { params: { start, end } }),
};

// Payment API functions
export const paymentsAPI = {
  getAll: (params = {}) => api.get('/payments', { params }),
  createIntent: (data) => api.post('/payments/create-intent', data),
  confirm: (data) => api.post('/payments/confirm', data),
  record: (data) => api.post('/payments/record', data),
  getAnalytics: (range) => api.get('/payments/analytics', { params: { range } }),
};

// Settings API functions
export const settingsAPI = {
  getAll: () => api.get('/settings'),
  updateProfile: (data) => api.put('/settings/profile', data),
  updateBusiness: (data) => api.put('/settings/business', data),
  updateNotifications: (data) => api.put('/settings/notifications', data),
  updateSystem: (data) => api.put('/settings/system', data),
  updateSecurity: (data) => api.put('/settings/security', data),
  changePassword: (data) => api.post('/settings/change-password', data),
};

// Dashboard API functions
export const dashboardAPI = {
  getStats: () => api.get('/dashboard'),
  getSummary: (range = 'month') => api.get('/dashboard/summary', { params: { range } }),
  getActivity: (limit = 10) => api.get('/dashboard/activity', { params: { limit } }),
};

// Time Tracking API functions
export const timeTrackingAPI = {
  getAll: (params = {}) => api.get('/time-tracking', { params }),
  getById: (id) => api.get(`/time-tracking/${id}`),
  create: (data) => api.post('/time-tracking', data),
  update: (id, data) => api.put(`/time-tracking/${id}`, data),
  delete: (id) => api.delete(`/time-tracking/${id}`),
  getByProject: (projectId, params = {}) => api.get(`/time-tracking/project/${projectId}`, { params }),
  getProjectSummary: (projectId) => api.get(`/time-tracking/project/${projectId}/summary`),
  getAnalytics: (range = 'month') => api.get('/time-tracking/analytics', { params: { range } }),
  startTimer: (data) => api.post('/time-tracking/timer/start', data),
  stopTimer: (id) => api.post(`/time-tracking/timer/${id}/stop`),
  getRunningTimers: () => api.get('/time-tracking/running'),
};

// Notifications API functions
export const notificationsAPI = {
  getAll: (params = {}) => api.get('/notifications', { params }),
  getUnreadCount: () => api.get('/notifications/unread-count'),
  markAsRead: (id) => api.put(`/notifications/${id}/read`),
  markAllAsRead: (category) => api.put('/notifications/read-all', { category }),
  delete: (id) => api.delete(`/notifications/${id}`),
  clearRead: () => api.delete('/notifications/clear-read'),
  clearOld: (days = 30) => api.delete('/notifications/clear-old', { params: { days } }),
};

// Reports API functions
export const reportsAPI = {
  getRevenue: (params = {}) => api.get('/reports/revenue', { params }),
  getClients: () => api.get('/reports/clients'),
  getProjects: () => api.get('/reports/projects'),
  getInvoices: () => api.get('/reports/invoices'),
  export: (type, format = 'json') => api.post('/reports/export', { type, format }),
};

// Uploads API functions
export const uploadsAPI = {
  uploadImage: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/uploads/image', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  uploadDocument: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/uploads/document', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  uploadAvatar: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/uploads/avatar', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  delete: (type, filename) => api.delete(`/uploads/${type}/${filename}`),
  getInfo: (type, filename) => api.get(`/uploads/${type}/${filename}/info`),
};

// User API functions (legacy - for backward compatibility)
export const usersAPI = {
  login: (data) => api.post('/auth/login', data),
  register: (data) => api.post('/auth/signup', data),
  getProfile: () => api.get('/settings'),
  updateProfile: (data) => api.put('/settings/profile', data),
};

// Admin API functions
export const adminAPI = {
  getDashboard: () => api.get('/admin/dashboard'),
  getUsers: (params) => api.get('/admin/users', { params }),
  deleteUser: (id) => api.delete(`/admin/users/${id}`),
  updateUserRole: (id, role) => api.put(`/admin/users/${id}/role`, { role }),
  toggleUserStatus: (id) => api.put(`/admin/users/${id}/toggle-status`),
  toggleUserAdmin: (id) => api.put(`/admin/users/${id}/toggle-admin`),
  getTools: (params) => api.get('/admin/tools', { params }),
  createTool: (data) => api.post('/admin/tools', data),
  updateTool: (id, data) => api.put(`/admin/tools/${id}`, data),
  deleteTool: (id) => api.delete(`/admin/tools/${id}`),
  toggleToolStatus: (id) => api.put(`/admin/tools/${id}/toggle-status`),
  getAnalytics: () => api.get('/admin/analytics'),
  getSettings: () => api.get('/admin/settings'),
  updateSettings: (data) => api.put('/admin/settings', data),
};

export default api;



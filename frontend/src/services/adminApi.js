import api from '../utils/api';

export const adminApi = {
  // Dashboard
  getDashboardStats: () => api.get('/admin/dashboard'),

  // Users
  getUsers: (filters = {}) => api.get('/admin/users', { params: filters }),
  createUser: (data) => api.post('/auth/register', data), // Reusing register for now
  deleteUser: (id) => api.delete(`/admin/users/${id}`),
  updateUserRole: (id, role) => api.put(`/admin/users/${id}/role`, { role }),
  toggleUserStatus: (id) => api.put(`/admin/users/${id}/toggle-status`),
  toggleAdminStatus: (id) => api.put(`/admin/users/${id}/toggle-admin`),

  // Tools
  getTools: (filters = {}) => api.get('/admin/tools', { params: filters }),
  createTool: (data) => api.post('/admin/tools', data),
  updateTool: (id, data) => api.put(`/admin/tools/${id}`, data),
  deleteTool: (id) => api.delete(`/admin/tools/${id}`),
  toggleToolStatus: (id) => api.put(`/admin/tools/${id}/toggle-status`),
  // Note: getToolById, getCategories, createCategory, updateCategory, deleteCategory are not mapped to backend yet.

  // Analytics
  getAnalytics: () => api.get('/admin/analytics'),

  // Settings
  getSystemSettings: () => api.get('/admin/settings'),
  updateSystemSettings: (data) => api.put('/admin/settings', data),
};

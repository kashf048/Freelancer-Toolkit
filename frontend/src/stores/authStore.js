import { create } from 'zustand';

export const useAuthStore = create((set) => ({
    user: JSON.parse(localStorage.getItem('user')) || null,
    isAuthenticated: !!localStorage.getItem('token'),
    token: localStorage.getItem('token') || null,

    login: (user, token) => {
        localStorage.setItem('user', JSON.stringify(user));
        localStorage.setItem('token', token);
        localStorage.setItem('isAuthenticated', 'true');
        set({ user, token, isAuthenticated: true });
    },

    logout: () => {
        localStorage.removeItem('user');
        localStorage.removeItem('token');
        localStorage.removeItem('isAuthenticated');
        set({ user: null, token: null, isAuthenticated: false });
    },

    updateUser: (updates) => {
        set((state) => {
            const updatedUser = { ...state.user, ...updates };
            localStorage.setItem('user', JSON.stringify(updatedUser));
            return { user: updatedUser };
        });
    },
}));

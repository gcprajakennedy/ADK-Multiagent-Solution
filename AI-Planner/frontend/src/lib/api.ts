import axios from 'axios';
import { auth } from './firebase';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use(
  async (config) => {
    if (auth && auth.currentUser) {
      const user = auth.currentUser;
      const token = await user.getIdToken();
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Handle unauthorized
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default api;

// API endpoints
export const tripAPI = {
  generate: (data: any) => api.post('/api/v1/trips/generate', data),
  get: (tripId: string) => api.get(`/api/v1/trips/${tripId}`),
  list: () => api.get('/api/v1/trips'),
  update: (tripId: string, data: any) => api.put(`/api/v1/trips/${tripId}`, data),
  delete: (tripId: string) => api.delete(`/api/v1/trips/${tripId}`),
  optimize: (tripId: string, request: string) => 
    api.post(`/api/v1/trips/${tripId}/optimize`, { request }),
};

export const bookingAPI = {
  create: (data: any) => api.post('/api/v1/bookings/create', data),
  get: (bookingId: string) => api.get(`/api/v1/bookings/${bookingId}`),
  list: () => api.get('/api/v1/bookings'),
  cancel: (bookingId: string, reason?: string) =>
    api.post(`/api/v1/bookings/${bookingId}/cancel`, { reason }),
  confirm: (bookingId: string) => api.post(`/api/v1/bookings/${bookingId}/confirm`),
};

export const paymentAPI = {
  createOrder: (bookingId: string) =>
    api.post('/api/v1/payments/create-order', null, { params: { booking_id: bookingId } }),
  verify: (data: any) => api.post('/api/v1/payments/verify', data),
  refund: (bookingId: string, amount?: number, reason?: string) =>
    api.post(`/api/v1/payments/refund/${bookingId}`, { amount, reason }),
  getStatus: (bookingId: string) => api.get(`/api/v1/payments/status/${bookingId}`),
};

export const recommendationAPI = {
  getDestinations: (limit?: number) =>
    api.get('/api/v1/recommendations/destinations', { params: { limit } }),
  getActivities: (params: any) =>
    api.post('/api/v1/recommendations/activities', null, { params }),
  searchPlaces: (params: any) => api.get('/api/v1/recommendations/places', { params }),
  getNearby: (params: any) => api.get('/api/v1/recommendations/nearby', { params }),
  getPlaceDetails: (placeId: string) =>
    api.get(`/api/v1/recommendations/place/${placeId}`),
  calculateRoute: (params: any) => api.post('/api/v1/recommendations/route', null, { params }),
};

export const userAPI = {
  getMe: () => api.get('/api/v1/users/me'),
  getProfile: () => api.get('/api/v1/users/profile'),
  updateProfile: (data: any) => api.put('/api/v1/users/profile', data),
  getStatistics: () => api.get('/api/v1/users/statistics'),
};

export const reasoningAPI = {
  query: (prompt: string, sessionId?: string) => 
    api.post('/api/v1/reasoning/query', { prompt, session_id: sessionId }),
  chat: (message: string, sessionId?: string) =>
    api.post('/api/v1/reasoning/query', { prompt: message, session_id: sessionId }),
};

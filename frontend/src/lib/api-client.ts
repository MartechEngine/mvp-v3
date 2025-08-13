import axios from 'axios';
import { getAuthTokens, setAuthTokens } from '@/lib/auth-storage';
import { isApiErrorResponse } from '@/types/api';

const apiClient = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add the access token to every request
apiClient.interceptors.request.use(
  (config) => {
    const tokens = getAuthTokens();
    if (tokens?.access) {
      config.headers.Authorization = `Bearer ${tokens.access}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor to handle token refresh and standardize error messages
apiClient.interceptors.response.use(
  (response) => response, // Directly return successful responses
  async (error) => {
    const originalRequest = error.config;
    const tokens = getAuthTokens();

    // Handle token refresh logic
    if (error.response?.status === 401 && tokens?.refresh && !originalRequest._retry) {
      originalRequest._retry = true; // Mark request as retried to prevent infinite loops
      try {
        const { data } = await axios.post(`${apiClient.defaults.baseURL}/auth/refresh`, {
          refresh: tokens.refresh,
        });
        setAuthTokens(data); // Store the new tokens
        apiClient.defaults.headers.common['Authorization'] = `Bearer ${data.access}`;
        originalRequest.headers.Authorization = `Bearer ${data.access}`;
        return apiClient(originalRequest); // Retry the original request with the new token
      } catch (refreshError) {
        // If refresh fails, redirect to login or handle accordingly
        console.error('Token refresh failed:', refreshError);
        // In a real app, you would redirect to login here
        return Promise.reject(refreshError);
      }
    }

    // Standardize error messages for consumption by React Query's onError
    if (axios.isAxiosError(error) && error.response) {
      const errorData = error.response.data;
      if (isApiErrorResponse(errorData)) {
        // Use the structured error message from our backend
        const friendlyError = new Error(errorData.error.message || 'An unknown API error occurred.');
        return Promise.reject(friendlyError);
      }
    }

    // Fallback for network errors or other issues
    return Promise.reject(new Error(error.message || 'A network error occurred.'));
  }
);

export default apiClient;

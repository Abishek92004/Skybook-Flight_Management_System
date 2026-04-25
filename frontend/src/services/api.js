import axios from 'axios';

// Create axios instance configured for the backend API
const api = axios.create({
  baseURL: 'http://localhost:8000',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response) {
      // Server responded with error status
      const status = error.response.status;
      const detail = error.response.data?.detail || 'An error occurred';
      
      // Map HTTP status codes to user-friendly messages
      const errorMessages = {
        404: 'Resource not found',
        400: typeof detail === 'string' ? detail : 'Invalid request data',
        422: detail, // Business logic errors (e.g., "Flight is fully booked")
        500: 'Server error. Please try again later',
      };
      
      const message = errorMessages[status] || detail;
      
      // Create enhanced error object
      const enhancedError = new Error(message);
      enhancedError.status = status;
      enhancedError.originalError = error;
      
      return Promise.reject(enhancedError);
    } else if (error.request) {
      // Network error - request made but no response received
      const networkError = new Error('Network error. Please check your connection');
      networkError.isNetworkError = true;
      networkError.originalError = error;
      
      return Promise.reject(networkError);
    } else {
      // Something else happened
      return Promise.reject(error);
    }
  }
);

// API Methods

/**
 * Fetch all flights with optional filters
 * @param {Object} filters - Optional filters { origin, destination, date }
 * @returns {Promise<Array>} Array of flight objects
 */
export const fetchFlights = async (filters = {}) => {
  const params = {};
  
  if (filters.origin) params.origin = filters.origin;
  if (filters.destination) params.destination = filters.destination;
  if (filters.date) params.date = filters.date;
  
  const response = await api.get('/flights/', { params });
  return response.data;
};

/**
 * Fetch a specific flight by ID
 * @param {number} id - Flight ID
 * @returns {Promise<Object>} Flight object
 */
export const fetchFlight = async (id) => {
  const response = await api.get(`/flights/${id}`);
  return response.data;
};

/**
 * Create a new flight
 * @param {Object} flightData - Flight data object
 * @returns {Promise<Object>} Created flight object
 */
export const createFlight = async (flightData) => {
  const response = await api.post('/flights/', flightData);
  return response.data;
};

/**
 * Book a seat on a flight
 * @param {number} flightId - Flight ID
 * @param {Object} bookingData - Booking data { passenger_name, passenger_email }
 * @returns {Promise<Object>} Booking object with assigned seat
 */
export const bookSeat = async (flightId, bookingData) => {
  const response = await api.post(`/flights/${flightId}/book`, bookingData);
  return response.data;
};

/**
 * Fetch seat map for a flight
 * @param {number} flightId - Flight ID
 * @returns {Promise<Object>} Seat map object with booked seats
 */
export const fetchSeatMap = async (flightId) => {
  const response = await api.get(`/flights/${flightId}/seats`);
  return response.data;
};

/**
 * Fetch all bookings
 * @returns {Promise<Array>} Array of booking objects with flight details
 */
export const fetchBookings = async () => {
  const response = await api.get('/bookings/');
  return response.data;
};

/**
 * Cancel a booking
 * @param {number} bookingId - Booking ID
 * @returns {Promise<Object>} Success message
 */
export const cancelBooking = async (bookingId) => {
  const response = await api.delete(`/bookings/${bookingId}`);
  return response.data;
};

export default api;

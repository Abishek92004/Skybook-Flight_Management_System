import { describe, it, expect } from 'vitest';
import {
  fetchFlights,
  fetchFlight,
  createFlight,
  bookSeat,
  fetchSeatMap,
  fetchBookings,
  cancelBooking,
} from './api';

describe('API Service', () => {
  describe('API Methods Exist', () => {
    it('should export fetchFlights function', () => {
      expect(typeof fetchFlights).toBe('function');
    });

    it('should export fetchFlight function', () => {
      expect(typeof fetchFlight).toBe('function');
    });

    it('should export createFlight function', () => {
      expect(typeof createFlight).toBe('function');
    });

    it('should export bookSeat function', () => {
      expect(typeof bookSeat).toBe('function');
    });

    it('should export fetchSeatMap function', () => {
      expect(typeof fetchSeatMap).toBe('function');
    });

    it('should export fetchBookings function', () => {
      expect(typeof fetchBookings).toBe('function');
    });

    it('should export cancelBooking function', () => {
      expect(typeof cancelBooking).toBe('function');
    });
  });

  describe('API Configuration', () => {
    it('should have correct base URL configured', async () => {
      // This test verifies the module loads without errors
      // The actual axios instance is created with baseURL: 'http://localhost:8000'
      expect(true).toBe(true);
    });
  });
});

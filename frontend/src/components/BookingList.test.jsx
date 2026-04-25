import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import BookingList from './BookingList';
import * as api from '../services/api';

// Mock the API module
vi.mock('../services/api');

describe('BookingList Component - Integration Tests', () => {
  const mockBookings = [
    {
      id: 1,
      flight_id: 1,
      passenger_name: 'Rajesh Kumar',
      passenger_email: 'rajesh@example.com',
      seat_number: '3C',
      booked_at: '2024-02-01T10:30:45',
      flight: {
        id: 1,
        code: 'AI101',
        origin: 'Chennai',
        destination: 'Mumbai',
        departure_time: '2024-06-01T06:00:00',
        arrival_time: '2024-06-01T08:30:00',
        total_seats: 30,
        available_seats: 12,
        price: 4500.00
      }
    },
    {
      id: 2,
      flight_id: 2,
      passenger_name: 'Priya Sharma',
      passenger_email: 'priya@example.com',
      seat_number: '5A',
      booked_at: '2024-02-02T14:20:30',
      flight: {
        id: 2,
        code: 'SG202',
        origin: 'Delhi',
        destination: 'Bengaluru',
        departure_time: '2024-06-02T09:00:00',
        arrival_time: '2024-06-02T12:00:00',
        total_seats: 50,
        available_seats: 25,
        price: 5200.00
      }
    }
  ];

  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('displays loading state initially', () => {
    api.fetchBookings.mockImplementation(() => new Promise(() => {})); // Never resolves
    
    render(<BookingList />);
    
    expect(screen.getByText('Loading bookings...')).toBeInTheDocument();
  });

  it('fetches and displays all bookings on mount', async () => {
    api.fetchBookings.mockResolvedValue(mockBookings);
    
    render(<BookingList />);
    
    // Wait for bookings to load
    await waitFor(() => {
      expect(screen.getByText('My Bookings')).toBeInTheDocument();
    });
    
    // Verify API was called
    expect(api.fetchBookings).toHaveBeenCalledTimes(1);
    
    // Verify all booking details are displayed
    expect(screen.getByText('AI101')).toBeInTheDocument();
    expect(screen.getByText('SG202')).toBeInTheDocument();
    expect(screen.getByText('Rajesh Kumar')).toBeInTheDocument();
    expect(screen.getByText('Priya Sharma')).toBeInTheDocument();
    expect(screen.getByText('Seat 3C')).toBeInTheDocument();
    expect(screen.getByText('Seat 5A')).toBeInTheDocument();
  });

  it('displays passenger name for each booking', async () => {
    api.fetchBookings.mockResolvedValue(mockBookings);
    
    render(<BookingList />);
    
    await waitFor(() => {
      expect(screen.getByText('Rajesh Kumar')).toBeInTheDocument();
      expect(screen.getByText('Priya Sharma')).toBeInTheDocument();
    });
  });

  it('displays flight code for each booking', async () => {
    api.fetchBookings.mockResolvedValue(mockBookings);
    
    render(<BookingList />);
    
    await waitFor(() => {
      expect(screen.getByText('AI101')).toBeInTheDocument();
      expect(screen.getByText('SG202')).toBeInTheDocument();
    });
  });

  it('displays origin and destination for each booking', async () => {
    api.fetchBookings.mockResolvedValue(mockBookings);
    
    render(<BookingList />);
    
    await waitFor(() => {
      expect(screen.getByText('Chennai → Mumbai')).toBeInTheDocument();
      expect(screen.getByText('Delhi → Bengaluru')).toBeInTheDocument();
    });
  });

  it('displays seat number for each booking', async () => {
    api.fetchBookings.mockResolvedValue(mockBookings);
    
    render(<BookingList />);
    
    await waitFor(() => {
      expect(screen.getByText('Seat 3C')).toBeInTheDocument();
      expect(screen.getByText('Seat 5A')).toBeInTheDocument();
    });
  });

  it('displays booking date for each booking', async () => {
    api.fetchBookings.mockResolvedValue(mockBookings);
    
    render(<BookingList />);
    
    await waitFor(() => {
      // Check that "Booked On" labels are present
      const bookedOnLabels = screen.getAllByText('Booked On');
      expect(bookedOnLabels.length).toBe(2);
    });
  });

  it('displays Cancel button for each booking', async () => {
    api.fetchBookings.mockResolvedValue(mockBookings);
    
    render(<BookingList />);
    
    await waitFor(() => {
      const cancelButtons = screen.getAllByText('Cancel Booking');
      expect(cancelButtons.length).toBe(2);
    });
  });

  it('shows confirmation dialog when Cancel button is clicked', async () => {
    api.fetchBookings.mockResolvedValue(mockBookings);
    
    render(<BookingList />);
    
    await waitFor(() => {
      expect(screen.getByText('AI101')).toBeInTheDocument();
    });
    
    // Click the first Cancel button
    const cancelButtons = screen.getAllByText('Cancel Booking');
    fireEvent.click(cancelButtons[0]);
    
    // Verify confirmation dialog appears
    await waitFor(() => {
      expect(screen.getByText('Confirm Cancellation')).toBeInTheDocument();
      expect(screen.getByText(/Are you sure you want to cancel your booking for flight/)).toBeInTheDocument();
      expect(screen.getByText('Yes, Cancel')).toBeInTheDocument();
      expect(screen.getByText('No, Keep It')).toBeInTheDocument();
    });
  });

  it('cancels booking when confirmation is accepted', async () => {
    api.fetchBookings.mockResolvedValue(mockBookings);
    api.cancelBooking.mockResolvedValue({ message: 'Booking cancelled successfully' });
    
    render(<BookingList />);
    
    await waitFor(() => {
      expect(screen.getByText('AI101')).toBeInTheDocument();
    });
    
    // Click the first Cancel button
    const cancelButtons = screen.getAllByText('Cancel Booking');
    fireEvent.click(cancelButtons[0]);
    
    // Wait for dialog and confirm
    await waitFor(() => {
      expect(screen.getByText('Confirm Cancellation')).toBeInTheDocument();
    });
    
    const confirmButton = screen.getByText('Yes, Cancel');
    fireEvent.click(confirmButton);
    
    // Verify API was called with correct booking ID
    await waitFor(() => {
      expect(api.cancelBooking).toHaveBeenCalledWith(1);
    });
  });

  it('removes booking from list after successful cancellation', async () => {
    api.fetchBookings.mockResolvedValue(mockBookings);
    api.cancelBooking.mockResolvedValue({ message: 'Booking cancelled successfully' });
    
    render(<BookingList />);
    
    await waitFor(() => {
      expect(screen.getByText('AI101')).toBeInTheDocument();
      expect(screen.getByText('SG202')).toBeInTheDocument();
    });
    
    // Click the first Cancel button
    const cancelButtons = screen.getAllByText('Cancel Booking');
    fireEvent.click(cancelButtons[0]);
    
    // Confirm cancellation
    await waitFor(() => {
      expect(screen.getByText('Yes, Cancel')).toBeInTheDocument();
    });
    
    const confirmButton = screen.getByText('Yes, Cancel');
    fireEvent.click(confirmButton);
    
    // Verify first booking is removed from list
    await waitFor(() => {
      expect(screen.queryByText('AI101')).not.toBeInTheDocument();
      expect(screen.queryByText('Rajesh Kumar')).not.toBeInTheDocument();
    });
    
    // Verify second booking is still present
    expect(screen.getByText('SG202')).toBeInTheDocument();
    expect(screen.getByText('Priya Sharma')).toBeInTheDocument();
  });

  it('closes dialog when No, Keep It is clicked', async () => {
    api.fetchBookings.mockResolvedValue(mockBookings);
    
    render(<BookingList />);
    
    await waitFor(() => {
      expect(screen.getByText('AI101')).toBeInTheDocument();
    });
    
    // Click Cancel button
    const cancelButtons = screen.getAllByText('Cancel Booking');
    fireEvent.click(cancelButtons[0]);
    
    // Wait for dialog
    await waitFor(() => {
      expect(screen.getByText('Confirm Cancellation')).toBeInTheDocument();
    });
    
    // Click No, Keep It
    const keepButton = screen.getByText('No, Keep It');
    fireEvent.click(keepButton);
    
    // Verify dialog is closed
    await waitFor(() => {
      expect(screen.queryByText('Confirm Cancellation')).not.toBeInTheDocument();
    });
    
    // Verify API was not called
    expect(api.cancelBooking).not.toHaveBeenCalled();
    
    // Verify booking is still in list
    expect(screen.getByText('AI101')).toBeInTheDocument();
  });

  it('displays error message when cancellation fails', async () => {
    api.fetchBookings.mockResolvedValue(mockBookings);
    api.cancelBooking.mockRejectedValue(new Error('Failed to cancel booking'));
    
    render(<BookingList />);
    
    await waitFor(() => {
      expect(screen.getByText('AI101')).toBeInTheDocument();
    });
    
    // Click Cancel button and confirm
    const cancelButtons = screen.getAllByText('Cancel Booking');
    fireEvent.click(cancelButtons[0]);
    
    await waitFor(() => {
      expect(screen.getByText('Yes, Cancel')).toBeInTheDocument();
    });
    
    const confirmButton = screen.getByText('Yes, Cancel');
    fireEvent.click(confirmButton);
    
    // Verify error message is displayed
    await waitFor(() => {
      expect(screen.getByText(/Failed to cancel booking/)).toBeInTheDocument();
    });
    
    // Verify booking is still in list
    expect(screen.getByText('AI101')).toBeInTheDocument();
  });

  it('displays message when no bookings exist', async () => {
    api.fetchBookings.mockResolvedValue([]);
    
    render(<BookingList />);
    
    await waitFor(() => {
      expect(screen.getByText('No bookings found')).toBeInTheDocument();
      expect(screen.getByText('Book a flight to see your reservations here')).toBeInTheDocument();
    });
  });

  it('displays error message when fetching bookings fails', async () => {
    api.fetchBookings.mockRejectedValue(new Error('Network error'));
    
    render(<BookingList />);
    
    await waitFor(() => {
      expect(screen.getByText(/Network error/)).toBeInTheDocument();
    });
  });

  it('disables Cancel button while cancellation is in progress', async () => {
    api.fetchBookings.mockResolvedValue(mockBookings);
    api.cancelBooking.mockImplementation(() => new Promise(resolve => setTimeout(resolve, 1000)));
    
    render(<BookingList />);
    
    await waitFor(() => {
      expect(screen.getByText('AI101')).toBeInTheDocument();
    });
    
    // Click Cancel button and confirm
    const cancelButtons = screen.getAllByText('Cancel Booking');
    fireEvent.click(cancelButtons[0]);
    
    await waitFor(() => {
      expect(screen.getByText('Yes, Cancel')).toBeInTheDocument();
    });
    
    const confirmButton = screen.getByText('Yes, Cancel');
    fireEvent.click(confirmButton);
    
    // Verify button shows "Cancelling..." state
    await waitFor(() => {
      expect(screen.getByText('Cancelling...')).toBeInTheDocument();
    });
  });
});

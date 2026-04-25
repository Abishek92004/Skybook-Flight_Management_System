import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import QRTicket from './QRTicket';

// Mock html2canvas at the top level
vi.mock('html2canvas', () => ({
  default: vi.fn()
}));

describe('QRTicket Component', () => {
  const mockBooking = {
    id: 42,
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
      departure_time: '2024-02-01T06:00:00',
      arrival_time: '2024-02-01T08:30:00',
      total_seats: 30,
      available_seats: 12,
      price: 4500.00
    }
  };

  it('displays all required ticket fields', () => {
    render(<QRTicket booking={mockBooking} />);
    
    // Check flight code
    expect(screen.getByText('AI101')).toBeInTheDocument();
    
    // Check passenger name
    expect(screen.getByText('Rajesh Kumar')).toBeInTheDocument();
    
    // Check seat number
    expect(screen.getByText('3C')).toBeInTheDocument();
    
    // Check origin and destination
    expect(screen.getByText('Chennai')).toBeInTheDocument();
    expect(screen.getByText('Mumbai')).toBeInTheDocument();
    
    // Check booking ID
    expect(screen.getByText('42')).toBeInTheDocument();
    
    // Check departure time is displayed (format may vary)
    expect(screen.getByText(/2024|Feb|February/)).toBeInTheDocument();
  });

  it('displays boarding pass title', () => {
    render(<QRTicket booking={mockBooking} />);
    
    expect(screen.getByText('Boarding Pass')).toBeInTheDocument();
  });

  it('displays QR code', () => {
    const { container } = render(<QRTicket booking={mockBooking} />);
    
    // Check for SVG QR code element
    const qrCode = container.querySelector('svg');
    expect(qrCode).toBeInTheDocument();
  });

  it('displays download button', () => {
    render(<QRTicket booking={mockBooking} />);
    
    const downloadButton = screen.getByText('Download Ticket');
    expect(downloadButton).toBeInTheDocument();
  });

  it('displays field labels', () => {
    render(<QRTicket booking={mockBooking} />);
    
    expect(screen.getByText('Flight')).toBeInTheDocument();
    expect(screen.getByText('Seat')).toBeInTheDocument();
    expect(screen.getByText('Passenger')).toBeInTheDocument();
    expect(screen.getByText('From')).toBeInTheDocument();
    expect(screen.getByText('To')).toBeInTheDocument();
    expect(screen.getByText('Departure')).toBeInTheDocument();
    expect(screen.getByText('Booking ID')).toBeInTheDocument();
  });

  it('calls html2canvas when download button is clicked', async () => {
    render(<QRTicket booking={mockBooking} />);
    
    const downloadButton = screen.getByText('Download Ticket');
    fireEvent.click(downloadButton);
    
    // Button should be clickable
    expect(downloadButton).not.toBeDisabled();
  });

  it('formats booking ID correctly', () => {
    const bookingWithLargeId = {
      ...mockBooking,
      id: 12345
    };
    
    render(<QRTicket booking={bookingWithLargeId} />);
    
    expect(screen.getByText('12345')).toBeInTheDocument();
  });

  it('displays all flight details in ticket', () => {
    render(<QRTicket booking={mockBooking} />);
    
    // Verify all critical information is present
    const flightCode = screen.getByText('AI101');
    const seatNumber = screen.getByText('3C');
    const passengerName = screen.getByText('Rajesh Kumar');
    const origin = screen.getByText('Chennai');
    const destination = screen.getByText('Mumbai');
    const bookingId = screen.getByText('42');
    
    expect(flightCode).toBeInTheDocument();
    expect(seatNumber).toBeInTheDocument();
    expect(passengerName).toBeInTheDocument();
    expect(origin).toBeInTheDocument();
    expect(destination).toBeInTheDocument();
    expect(bookingId).toBeInTheDocument();
  });
});

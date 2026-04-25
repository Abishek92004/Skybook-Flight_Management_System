import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import FlightCard from './FlightCard';

describe('FlightCard Component', () => {
  const mockFlight = {
    id: 1,
    code: 'AI101',
    origin: 'Chennai',
    destination: 'Mumbai',
    departure_time: '2024-06-01T06:00:00',
    arrival_time: '2024-06-01T08:30:00',
    available_seats: 15,
    price: 4500.00,
    total_seats: 30
  };

  it('displays all flight information', () => {
    const mockOnBookNow = vi.fn();
    render(<FlightCard flight={mockFlight} onBookNow={mockOnBookNow} />);
    
    // Check flight code
    expect(screen.getByText('AI101')).toBeInTheDocument();
    
    // Check origin and destination
    expect(screen.getByText('Chennai')).toBeInTheDocument();
    expect(screen.getByText('Mumbai')).toBeInTheDocument();
    
    // Check available seats
    expect(screen.getByText('15 seats available')).toBeInTheDocument();
    
    // Check price with ₹ symbol
    expect(screen.getByText('₹4,500')).toBeInTheDocument();
  });

  it('formats price with comma separators', () => {
    const expensiveFlight = {
      ...mockFlight,
      price: 15000.00
    };
    
    const mockOnBookNow = vi.fn();
    render(<FlightCard flight={expensiveFlight} onBookNow={mockOnBookNow} />);
    
    expect(screen.getByText('₹15,000')).toBeInTheDocument();
  });

  it('calls onBookNow when Book Now button is clicked', () => {
    const mockOnBookNow = vi.fn();
    render(<FlightCard flight={mockFlight} onBookNow={mockOnBookNow} />);
    
    const bookButton = screen.getByText('Book Now');
    fireEvent.click(bookButton);
    
    expect(mockOnBookNow).toHaveBeenCalledWith(mockFlight);
  });

  it('disables Book Now button when flight is fully booked', () => {
    const fullyBookedFlight = {
      ...mockFlight,
      available_seats: 0
    };
    
    const mockOnBookNow = vi.fn();
    render(<FlightCard flight={fullyBookedFlight} onBookNow={mockOnBookNow} />);
    
    const bookButton = screen.getByText('Fully Booked');
    expect(bookButton).toBeDisabled();
    
    fireEvent.click(bookButton);
    expect(mockOnBookNow).not.toHaveBeenCalled();
  });

  it('shows green badge for flights with more than 10 seats', () => {
    const mockOnBookNow = vi.fn();
    const { container } = render(<FlightCard flight={mockFlight} onBookNow={mockOnBookNow} />);
    
    const badge = screen.getByText('15 seats available');
    expect(badge.className).toContain('green');
  });

  it('shows yellow badge for flights with 1-10 seats', () => {
    const lowSeatsFlight = {
      ...mockFlight,
      available_seats: 5
    };
    
    const mockOnBookNow = vi.fn();
    render(<FlightCard flight={lowSeatsFlight} onBookNow={mockOnBookNow} />);
    
    const badge = screen.getByText('5 seats available');
    expect(badge.className).toContain('yellow');
  });

  it('shows red badge for fully booked flights', () => {
    const fullyBookedFlight = {
      ...mockFlight,
      available_seats: 0
    };
    
    const mockOnBookNow = vi.fn();
    render(<FlightCard flight={fullyBookedFlight} onBookNow={mockOnBookNow} />);
    
    const badge = screen.getByText('0 seats available');
    expect(badge.className).toContain('red');
  });

  it('displays departure and arrival times', () => {
    const mockOnBookNow = vi.fn();
    render(<FlightCard flight={mockFlight} onBookNow={mockOnBookNow} />);
    
    // Times should be formatted (exact format may vary by locale)
    // Just check that time elements are present
    const timeElements = screen.getAllByText(/AM|PM|am|pm/i);
    expect(timeElements.length).toBeGreaterThanOrEqual(2);
  });
});

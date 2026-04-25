import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import Hero from './Hero';

describe('Hero Component', () => {
  it('renders search interface with all inputs', () => {
    const mockOnSearch = vi.fn();
    render(<Hero onSearch={mockOnSearch} />);
    
    // Check for heading
    expect(screen.getByText('Find Your Perfect Flight')).toBeInTheDocument();
    
    // Check for input labels
    expect(screen.getByLabelText('From')).toBeInTheDocument();
    expect(screen.getByLabelText('To')).toBeInTheDocument();
    expect(screen.getByLabelText('Date')).toBeInTheDocument();
  });

  it('calls onSearch when origin is changed', () => {
    const mockOnSearch = vi.fn();
    render(<Hero onSearch={mockOnSearch} />);
    
    const originSelect = screen.getByLabelText('From');
    fireEvent.change(originSelect, { target: { value: 'Chennai' } });
    
    expect(mockOnSearch).toHaveBeenCalledWith({
      origin: 'Chennai',
      destination: '',
      date: ''
    });
  });

  it('calls onSearch when destination is changed', () => {
    const mockOnSearch = vi.fn();
    render(<Hero onSearch={mockOnSearch} />);
    
    const destinationSelect = screen.getByLabelText('To');
    fireEvent.change(destinationSelect, { target: { value: 'Mumbai' } });
    
    expect(mockOnSearch).toHaveBeenCalledWith({
      origin: '',
      destination: 'Mumbai',
      date: ''
    });
  });

  it('calls onSearch when date is changed', () => {
    const mockOnSearch = vi.fn();
    render(<Hero onSearch={mockOnSearch} />);
    
    const dateInput = screen.getByLabelText('Date');
    fireEvent.change(dateInput, { target: { value: '2024-06-01' } });
    
    expect(mockOnSearch).toHaveBeenCalledWith({
      origin: '',
      destination: '',
      date: '2024-06-01'
    });
  });

  it('displays all Indian cities in dropdowns', () => {
    const mockOnSearch = vi.fn();
    render(<Hero onSearch={mockOnSearch} />);
    
    const cities = ['Chennai', 'Mumbai', 'Delhi', 'Bengaluru', 'Hyderabad', 'Kolkata'];
    
    cities.forEach(city => {
      // Each city should appear twice (once in origin, once in destination)
      const cityOptions = screen.getAllByText(city);
      expect(cityOptions.length).toBeGreaterThanOrEqual(2);
    });
  });
});

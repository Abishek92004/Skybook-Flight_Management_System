import { useState, useEffect } from 'react';
import SeatMap from './SeatMap';
import QRTicket from './QRTicket';
import { fetchFlight, bookSeat } from '../services/api';

const BookingModal = ({ flight, isOpen, onClose }) => {
  const [selectedSeat, setSelectedSeat] = useState(null);
  const [passengerName, setPassengerName] = useState('');
  const [passengerEmail, setPassengerEmail] = useState('');
  const [availableSeats, setAvailableSeats] = useState(flight?.available_seats || 0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [booking, setBooking] = useState(null);
  const [validationErrors, setValidationErrors] = useState({});

  // Real-time availability polling
  useEffect(() => {
    if (!isOpen || !flight) return;

    const interval = setInterval(async () => {
      try {
        const updatedFlight = await fetchFlight(flight.id);
        setAvailableSeats(updatedFlight.available_seats);
      } catch (err) {
        console.error('Error polling flight availability:', err);
      }
    }, 5000);

    return () => clearInterval(interval);
  }, [isOpen, flight]);

  // Reset state when modal opens/closes
  useEffect(() => {
    if (isOpen) {
      setSelectedSeat(null);
      setPassengerName('');
      setPassengerEmail('');
      setError(null);
      setValidationErrors({});
      setBooking(null);
      setAvailableSeats(flight?.available_seats || 0);
    }
  }, [isOpen, flight]);

  const validateForm = () => {
    const errors = {};
    
    if (!passengerName.trim()) {
      errors.passengerName = 'Passenger name is required';
    }
    
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!passengerEmail.trim()) {
      errors.passengerEmail = 'Email is required';
    } else if (!emailRegex.test(passengerEmail)) {
      errors.passengerEmail = 'Invalid email format';
    }
    
    setValidationErrors(errors);
    return Object.keys(errors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!validateForm()) {
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const bookingData = {
        passenger_name: passengerName.trim(),
        passenger_email: passengerEmail.trim()
      };

      const result = await bookSeat(flight.id, bookingData);
      setBooking(result);
    } catch (err) {
      if (err.status === 422) {
        setError('Flight is fully booked');
      } else if (err.status === 400) {
        setError(err.message || 'Invalid booking data');
      } else {
        setError(err.message || 'Failed to book seat');
      }
      console.error('Error booking seat:', err);
    } finally {
      setLoading(false);
    }
  };

  if (!isOpen) return null;

  // Show QR ticket if booking is successful
  if (booking) {
    return (
      <div className="fixed inset-0 bg-black bg-opacity-80 backdrop-blur-sm flex items-center justify-center z-50 p-4 overflow-y-auto">
        <div className="glass-card p-8 max-w-2xl w-full my-8 hover:shadow-2xl hover:shadow-green-500/20 transition-all duration-500">
          <div className="text-center mb-6">
            <div className="text-6xl mb-4 animate-bounce">✅</div>
            <h2 className="text-3xl font-bold bg-gradient-to-r from-green-400 to-blue-400 bg-clip-text text-transparent mb-2">
              Booking Confirmed!
            </h2>
            <p className="text-gray-300">Your seat has been successfully booked</p>
          </div>

          <QRTicket booking={booking} />

          <div className="mt-8 text-center">
            <button
              onClick={onClose}
              className="group relative px-8 py-3 bg-gradient-to-r from-green-500 to-blue-500 text-white font-semibold rounded-lg overflow-hidden transition-all duration-300 hover:scale-105 hover:shadow-lg hover:shadow-green-500/50"
            >
              <span className="relative z-10 flex items-center justify-center">
                <svg className="w-5 h-5 mr-2 group-hover:rotate-12 transition-transform duration-300" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd"/>
                </svg>
                Close
              </span>
              <div className="absolute inset-0 bg-white opacity-0 group-hover:opacity-20 transition-opacity duration-300"></div>
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-80 backdrop-blur-sm flex items-center justify-center z-50 p-4 overflow-y-auto">
      <div className="glass-card p-8 max-w-4xl w-full my-8 hover:shadow-2xl hover:shadow-blue-500/20 transition-all duration-500">
        {/* Header */}
        <div className="flex justify-between items-start mb-6">
          <div className="group">
            <h2 className="text-3xl font-bold text-white mb-2 group-hover:text-[var(--electric-blue)] transition-colors duration-300">
              Book Your Flight
            </h2>
            <p className="text-gray-300 flex items-center">
              <svg className="w-5 h-5 mr-2 text-[var(--electric-blue)] group-hover:rotate-12 transition-transform duration-300" fill="currentColor" viewBox="0 0 20 20">
                <path d="M10.894 2.553a1 1 0 00-1.788 0l-7 14a1 1 0 001.169 1.409l5-1.429A1 1 0 009 15.571V11a1 1 0 112 0v4.571a1 1 0 00.725.962l5 1.428a1 1 0 001.17-1.408l-7-14z"/>
              </svg>
              {flight.code} • {flight.origin} → {flight.destination}
            </p>
          </div>
          <button
            onClick={onClose}
            className="group text-gray-400 hover:text-white text-3xl leading-none transition-all duration-300 hover:scale-110 hover:rotate-90"
          >
            <span className="block group-hover:animate-spin">×</span>
          </button>
        </div>

        {/* Availability Counter */}
        <div className="mb-6 flex items-center gap-3">
          <div className="flex items-center gap-2 group">
            <div className="w-3 h-3 bg-[var(--electric-blue)] rounded-full pulse-premium"></div>
            <span className="text-white font-semibold group-hover:text-[var(--electric-blue)] transition-colors duration-300">
              {availableSeats} seats available
            </span>
            <svg className="w-4 h-4 text-[var(--electric-blue)] group-hover:scale-110 transition-transform duration-300" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd"/>
            </svg>
          </div>
        </div>

        {/* Error Message */}
        {error && (
          <div className="mb-6 p-4 bg-red-500 bg-opacity-20 border border-red-400 rounded-lg hover:bg-opacity-30 transition-all duration-300">
            <p className="text-red-300 flex items-center">
              <svg className="w-5 h-5 mr-2" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clipRule="evenodd"/>
              </svg>
              {error}
            </p>
          </div>
        )}

        {/* Seat Map */}
        <div className="mb-8">
          <SeatMap
            flightId={flight.id}
            totalSeats={flight.total_seats}
            onSeatSelect={setSelectedSeat}
          />
        </div>

        {/* Booking Form */}
        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="group">
            <label htmlFor="passengerName" className="block text-white font-semibold mb-2 flex items-center group-hover:text-[var(--electric-blue)] transition-colors duration-300">
              <svg className="w-5 h-5 mr-2 group-hover:scale-110 transition-transform duration-300" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M10 9a3 3 0 100-6 3 3 0 000 6zm-7 9a7 7 0 1114 0H3z" clipRule="evenodd"/>
              </svg>
              Passenger Name *
            </label>
            <input
              type="text"
              id="passengerName"
              value={passengerName}
              onChange={(e) => setPassengerName(e.target.value)}
              className={`w-full px-4 py-3 rounded-lg bg-white bg-opacity-10 border ${
                validationErrors.passengerName ? 'border-red-400' : 'border-white border-opacity-20'
              } text-white focus:outline-none focus:ring-2 focus:ring-[var(--electric-blue)] focus:border-transparent hover:bg-opacity-15 transition-all duration-300`}
              placeholder="Enter your full name"
            />
            {validationErrors.passengerName && (
              <p className="text-red-300 text-sm mt-1 flex items-center">
                <svg className="w-4 h-4 mr-1" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clipRule="evenodd"/>
                </svg>
                {validationErrors.passengerName}
              </p>
            )}
          </div>

          <div className="group">
            <label htmlFor="passengerEmail" className="block text-white font-semibold mb-2 flex items-center group-hover:text-[var(--electric-blue)] transition-colors duration-300">
              <svg className="w-5 h-5 mr-2 group-hover:scale-110 transition-transform duration-300" fill="currentColor" viewBox="0 0 20 20">
                <path d="M2.003 5.884L10 9.882l7.997-3.998A2 2 0 0016 4H4a2 2 0 00-1.997 1.884z"/>
                <path d="M18 8.118l-8 4-8-4V14a2 2 0 002 2h12a2 2 0 002-2V8.118z"/>
              </svg>
              Email Address *
            </label>
            <input
              type="email"
              id="passengerEmail"
              value={passengerEmail}
              onChange={(e) => setPassengerEmail(e.target.value)}
              className={`w-full px-4 py-3 rounded-lg bg-white bg-opacity-10 border ${
                validationErrors.passengerEmail ? 'border-red-400' : 'border-white border-opacity-20'
              } text-white focus:outline-none focus:ring-2 focus:ring-[var(--electric-blue)] focus:border-transparent hover:bg-opacity-15 transition-all duration-300`}
              placeholder="your.email@example.com"
            />
            {validationErrors.passengerEmail && (
              <p className="text-red-300 text-sm mt-1 flex items-center">
                <svg className="w-4 h-4 mr-1" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clipRule="evenodd"/>
                </svg>
                {validationErrors.passengerEmail}
              </p>
            )}
          </div>

          <div className="flex gap-4 pt-4">
            <button
              type="button"
              onClick={onClose}
              className="group flex-1 px-6 py-3 bg-gray-500 bg-opacity-20 border border-gray-400 rounded-lg text-gray-300 font-semibold hover:bg-opacity-30 hover:scale-105 transition-all duration-300 overflow-hidden relative"
            >
              <span className="relative z-10 flex items-center justify-center">
                <svg className="w-5 h-5 mr-2 group-hover:rotate-180 transition-transform duration-300" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clipRule="evenodd"/>
                </svg>
                Cancel
              </span>
              <div className="absolute inset-0 bg-white opacity-0 group-hover:opacity-10 transition-opacity duration-300"></div>
            </button>
            <button
              type="submit"
              disabled={loading || availableSeats === 0}
              className="group flex-1 px-6 py-3 bg-gradient-to-r from-[var(--electric-blue)] to-[var(--purple)] text-white font-semibold rounded-lg disabled:opacity-50 disabled:cursor-not-allowed hover:scale-105 hover:shadow-lg hover:shadow-blue-500/50 transition-all duration-300 overflow-hidden relative"
            >
              <span className="relative z-10 flex items-center justify-center">
                {loading ? (
                  <>
                    <svg className="w-5 h-5 mr-2 animate-spin" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                    </svg>
                    Booking...
                  </>
                ) : availableSeats === 0 ? (
                  <>
                    <svg className="w-5 h-5 mr-2" fill="currentColor" viewBox="0 0 20 20">
                      <path fillRule="evenodd" d="M13.477 14.89A6 6 0 015.11 6.524l8.367 8.368zm1.414-1.414L6.524 5.11a6 6 0 018.367 8.367zM18 10a8 8 0 11-16 0 8 8 0 0116 0z" clipRule="evenodd"/>
                    </svg>
                    Fully Booked
                  </>
                ) : (
                  <>
                    <svg className="w-5 h-5 mr-2 group-hover:rotate-12 transition-transform duration-300" fill="currentColor" viewBox="0 0 20 20">
                      <path d="M10.894 2.553a1 1 0 00-1.788 0l-7 14a1 1 0 001.169 1.409l5-1.429A1 1 0 009 15.571V11a1 1 0 112 0v4.571a1 1 0 00.725.962l5 1.428a1 1 0 001.17-1.408l-7-14z"/>
                    </svg>
                    Confirm Booking
                  </>
                )}
              </span>
              {!loading && availableSeats > 0 && (
                <div className="absolute inset-0 bg-white opacity-0 group-hover:opacity-20 transition-opacity duration-300"></div>
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default BookingModal;

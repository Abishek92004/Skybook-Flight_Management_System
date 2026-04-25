import { useState, useEffect } from 'react';
import { fetchBookings, cancelBooking } from '../services/api';

const BookingList = () => {
  const [bookings, setBookings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [cancellingId, setCancellingId] = useState(null);
  const [showConfirmDialog, setShowConfirmDialog] = useState(false);
  const [bookingToCancel, setBookingToCancel] = useState(null);

  // Load bookings on component mount
  useEffect(() => {
    loadBookings();
  }, []);

  const loadBookings = async () => {
    setLoading(true);
    setError(null);
    
    try {
      const data = await fetchBookings();
      setBookings(data);
    } catch (err) {
      setError(err.message || 'Failed to load bookings');
      console.error('Error fetching bookings:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleCancelClick = (booking) => {
    setBookingToCancel(booking);
    setShowConfirmDialog(true);
  };

  const handleConfirmCancel = async () => {
    if (!bookingToCancel) return;

    setCancellingId(bookingToCancel.id);
    setShowConfirmDialog(false);

    try {
      await cancelBooking(bookingToCancel.id);
      // Remove booking from displayed list
      setBookings(bookings.filter(b => b.id !== bookingToCancel.id));
      setBookingToCancel(null);
    } catch (err) {
      setError(err.message || 'Failed to cancel booking');
      console.error('Error cancelling booking:', err);
    } finally {
      setCancellingId(null);
    }
  };

  const handleCancelDialog = () => {
    setShowConfirmDialog(false);
    setBookingToCancel(null);
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-IN', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  if (loading) {
    return (
      <div className="container mx-auto px-4 pt-24 pb-8">
        <div className="text-center text-white text-xl">
          <div className="inline-block animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-[var(--electric-blue)] mb-4"></div>
          <p className="animate-pulse">Loading your bookings...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 pt-24 pb-8">
      <div className="text-center mb-8">
        <h1 className="text-4xl font-bold bg-gradient-to-r from-blue-400 via-purple-500 to-cyan-400 bg-clip-text text-transparent mb-2">
          My Bookings
        </h1>
        <p className="text-gray-300">Manage your flight reservations</p>
      </div>

      {error && (
        <div className="glass-card p-6 bg-red-500 bg-opacity-20 border-red-400 text-center mb-6 hover:bg-opacity-30 transition-all duration-300">
          <p className="text-red-300 text-lg flex items-center justify-center">
            <svg className="w-6 h-6 mr-2" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clipRule="evenodd"/>
            </svg>
            {error}
          </p>
        </div>
      )}

      {bookings.length === 0 ? (
        <div className="glass-card p-8 text-center hover:shadow-2xl hover:shadow-blue-500/20 transition-all duration-500">
          <div className="text-6xl mb-4">✈️</div>
          <p className="text-gray-300 text-lg mb-2">No bookings found</p>
          <p className="text-gray-400">Book a flight to see your reservations here</p>
        </div>
      ) : (
        <div className="space-y-6">
          {bookings.map((booking, index) => (
            <div 
              key={booking.id} 
              className="glass-card p-6 hover:shadow-2xl hover:shadow-blue-500/30 hover:scale-[1.02] transition-all duration-500 group"
              style={{ animationDelay: `${index * 100}ms` }}
            >
              <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-6">
                {/* Booking Details */}
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-4">
                    <div className="flex items-center gap-2">
                      <svg className="w-6 h-6 text-[var(--electric-blue)] group-hover:rotate-12 transition-transform duration-300" fill="currentColor" viewBox="0 0 20 20">
                        <path d="M10.894 2.553a1 1 0 00-1.788 0l-7 14a1 1 0 001.169 1.409l5-1.429A1 1 0 009 15.571V11a1 1 0 112 0v4.571a1 1 0 00.725.962l5 1.428a1 1 0 001.17-1.408l-7-14z"/>
                      </svg>
                      <h3 className="text-2xl font-bold text-white group-hover:text-[var(--electric-blue)] transition-colors duration-300">
                        {booking.flight.code}
                      </h3>
                    </div>
                    <span className="px-3 py-1 bg-gradient-to-r from-[var(--electric-blue)]/20 to-[var(--purple)]/20 border border-[var(--electric-blue)] rounded-full text-[var(--electric-blue)] text-sm font-semibold group-hover:scale-105 transition-transform duration-300">
                      Seat {booking.seat_number}
                    </span>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6 text-gray-300">
                    {/* Passenger Info */}
                    <div className="group/item">
                      <p className="text-sm text-gray-400 mb-1 flex items-center">
                        <svg className="w-4 h-4 mr-1 group-hover/item:scale-110 transition-transform duration-300" fill="currentColor" viewBox="0 0 20 20">
                          <path fillRule="evenodd" d="M10 9a3 3 0 100-6 3 3 0 000 6zm-7 9a7 7 0 1114 0H3z" clipRule="evenodd"/>
                        </svg>
                        Passenger
                      </p>
                      <p className="text-lg font-semibold text-white group-hover/item:text-[var(--electric-blue)] transition-colors duration-300">
                        {booking.passenger_name}
                      </p>
                    </div>

                    {/* Route */}
                    <div className="group/item">
                      <p className="text-sm text-gray-400 mb-1 flex items-center">
                        <svg className="w-4 h-4 mr-1 group-hover/item:scale-110 transition-transform duration-300" fill="currentColor" viewBox="0 0 20 20">
                          <path fillRule="evenodd" d="M5.05 4.05a7 7 0 119.9 9.9L10 18.9l-4.95-4.95a7 7 0 010-9.9zM10 11a2 2 0 100-4 2 2 0 000 4z" clipRule="evenodd"/>
                        </svg>
                        Route
                      </p>
                      <p className="text-lg font-semibold text-white group-hover/item:text-[var(--electric-blue)] transition-colors duration-300 flex items-center">
                        {booking.flight.origin}
                        <svg className="w-5 h-5 mx-2 text-[var(--electric-blue)] group-hover/item:translate-x-1 transition-transform duration-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7l5 5m0 0l-5 5m5-5H6" />
                        </svg>
                        {booking.flight.destination}
                      </p>
                    </div>

                    {/* Departure */}
                    <div className="group/item">
                      <p className="text-sm text-gray-400 mb-1 flex items-center">
                        <svg className="w-4 h-4 mr-1 group-hover/item:scale-110 transition-transform duration-300" fill="currentColor" viewBox="0 0 20 20">
                          <path fillRule="evenodd" d="M6 2a1 1 0 00-1 1v1H4a2 2 0 00-2 2v10a2 2 0 002 2h12a2 2 0 002-2V6a2 2 0 00-2-2h-1V3a1 1 0 10-2 0v1H7V3a1 1 0 00-1-1zm0 5a1 1 0 000 2h8a1 1 0 100-2H6z" clipRule="evenodd"/>
                        </svg>
                        Departure
                      </p>
                      <p className="text-lg text-white group-hover/item:text-[var(--electric-blue)] transition-colors duration-300">
                        {formatDate(booking.flight.departure_time)}
                      </p>
                    </div>

                    {/* Booking Date */}
                    <div className="group/item">
                      <p className="text-sm text-gray-400 mb-1 flex items-center">
                        <svg className="w-4 h-4 mr-1 group-hover/item:scale-110 transition-transform duration-300" fill="currentColor" viewBox="0 0 20 20">
                          <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd"/>
                        </svg>
                        Booked On
                      </p>
                      <p className="text-lg text-white group-hover/item:text-[var(--electric-blue)] transition-colors duration-300">
                        {formatDate(booking.booked_at)}
                      </p>
                    </div>
                  </div>
                </div>

                {/* Cancel Button */}
                <div className="flex items-center">
                  <button
                    onClick={() => handleCancelClick(booking)}
                    disabled={cancellingId === booking.id}
                    className="group/btn relative px-6 py-3 bg-red-500 bg-opacity-20 border border-red-400 rounded-lg text-red-300 font-semibold hover:bg-opacity-30 hover:border-red-300 hover:scale-105 transition-all duration-300 disabled:opacity-50 disabled:cursor-not-allowed overflow-hidden"
                  >
                    <span className="relative z-10 flex items-center">
                      {cancellingId === booking.id ? (
                        <>
                          <svg className="w-5 h-5 mr-2 animate-spin" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                          </svg>
                          Cancelling...
                        </>
                      ) : (
                        <>
                          <svg className="w-5 h-5 mr-2 group-hover/btn:rotate-180 transition-transform duration-300" fill="currentColor" viewBox="0 0 20 20">
                            <path fillRule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clipRule="evenodd"/>
                          </svg>
                          Cancel Booking
                        </>
                      )}
                    </span>
                    <div className="absolute inset-0 bg-red-400 opacity-0 group-hover/btn:opacity-10 transition-opacity duration-300"></div>
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Confirmation Dialog */}
      {showConfirmDialog && bookingToCancel && (
        <div className="fixed inset-0 bg-black bg-opacity-80 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="glass-card p-8 max-w-md w-full hover:shadow-2xl hover:shadow-red-500/20 transition-all duration-500">
            <div className="text-center mb-6">
              <div className="text-6xl mb-4">⚠️</div>
              <h2 className="text-2xl font-bold text-white mb-4">Confirm Cancellation</h2>
              <p className="text-gray-300">
                Are you sure you want to cancel your booking for flight{' '}
                <span className="font-semibold text-[var(--electric-blue)]">{bookingToCancel.flight.code}</span>
                {' '}(Seat {bookingToCancel.seat_number})?
              </p>
            </div>
            <div className="flex gap-4">
              <button
                onClick={handleConfirmCancel}
                className="group flex-1 px-6 py-3 bg-red-500 bg-opacity-20 border border-red-400 rounded-lg text-red-300 font-semibold hover:bg-opacity-30 hover:border-red-300 hover:scale-105 transition-all duration-300 overflow-hidden relative"
              >
                <span className="relative z-10 flex items-center justify-center">
                  <svg className="w-5 h-5 mr-2 group-hover:rotate-180 transition-transform duration-300" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd"/>
                  </svg>
                  Yes, Cancel
                </span>
                <div className="absolute inset-0 bg-red-400 opacity-0 group-hover:opacity-10 transition-opacity duration-300"></div>
              </button>
              <button
                onClick={handleCancelDialog}
                className="group flex-1 px-6 py-3 bg-gray-500 bg-opacity-20 border border-gray-400 rounded-lg text-gray-300 font-semibold hover:bg-opacity-30 hover:border-gray-300 hover:scale-105 transition-all duration-300 overflow-hidden relative"
              >
                <span className="relative z-10 flex items-center justify-center">
                  <svg className="w-5 h-5 mr-2 group-hover:rotate-180 transition-transform duration-300" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clipRule="evenodd"/>
                  </svg>
                  No, Keep It
                </span>
                <div className="absolute inset-0 bg-gray-400 opacity-0 group-hover:opacity-10 transition-opacity duration-300"></div>
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default BookingList;

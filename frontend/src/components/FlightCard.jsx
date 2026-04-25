import React from 'react';

const FlightCard = ({ flight, onBookNow }) => {
  // Format price with ₹ symbol and comma separators
  const formatPrice = (price) => {
    return `₹${parseFloat(price).toLocaleString('en-IN')}`;
  };

  // Format datetime to readable format
  const formatTime = (datetime) => {
    const date = new Date(datetime);
    return date.toLocaleTimeString('en-IN', { 
      hour: '2-digit', 
      minute: '2-digit',
      hour12: true 
    });
  };

  const formatDate = (datetime) => {
    const date = new Date(datetime);
    return date.toLocaleDateString('en-IN', { 
      day: 'numeric',
      month: 'short',
      year: 'numeric'
    });
  };

  return (
    <div className="glass-card p-6 hover:shadow-2xl hover:shadow-blue-500/30 hover:scale-[1.02] transition-all duration-300 group cursor-pointer">
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        {/* Flight Info */}
        <div className="flex-1">
          <div className="flex items-center gap-3 mb-3">
            <div className="flex items-center gap-2">
              <svg className="w-6 h-6 text-[var(--electric-blue)] group-hover:rotate-12 transition-transform duration-300" fill="currentColor" viewBox="0 0 20 20">
                <path d="M10.894 2.553a1 1 0 00-1.788 0l-7 14a1 1 0 001.169 1.409l5-1.429A1 1 0 009 15.571V11a1 1 0 112 0v4.571a1 1 0 00.725.962l5 1.428a1 1 0 001.17-1.408l-7-14z"/>
              </svg>
              <h3 className="text-2xl font-bold text-white group-hover:text-[var(--electric-blue)] transition-colors duration-300">{flight.code}</h3>
            </div>
            <span className={`px-3 py-1 rounded-full text-sm font-semibold transition-all duration-300 group-hover:scale-105 ${
              flight.available_seats > 10 
                ? 'bg-green-500 bg-opacity-20 text-green-300 group-hover:bg-opacity-30' 
                : flight.available_seats > 0
                ? 'bg-yellow-500 bg-opacity-20 text-yellow-300 group-hover:bg-opacity-30'
                : 'bg-red-500 bg-opacity-20 text-red-300 group-hover:bg-opacity-30'
            }`}>
              {flight.available_seats} seats available
            </span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-white">
            {/* Origin */}
            <div className="group/location">
              <p className="text-gray-400 text-sm mb-1 flex items-center">
                <svg className="w-4 h-4 mr-1 group-hover/location:scale-110 transition-transform duration-300" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M5.05 4.05a7 7 0 119.9 9.9L10 18.9l-4.95-4.95a7 7 0 010-9.9zM10 11a2 2 0 100-4 2 2 0 000 4z" clipRule="evenodd"/>
                </svg>
                From
              </p>
              <p className="text-lg font-semibold group-hover:text-[var(--electric-blue)] transition-colors duration-300">{flight.origin}</p>
              <p className="text-sm text-gray-300">{formatTime(flight.departure_time)}</p>
            </div>

            {/* Arrow */}
            <div className="flex items-center justify-center">
              <svg 
                className="w-8 h-8 text-[var(--electric-blue)] group-hover:translate-x-2 transition-transform duration-300" 
                fill="none" 
                stroke="currentColor" 
                viewBox="0 0 24 24"
              >
                <path 
                  strokeLinecap="round" 
                  strokeLinejoin="round" 
                  strokeWidth={2} 
                  d="M13 7l5 5m0 0l-5 5m5-5H6" 
                />
              </svg>
            </div>

            {/* Destination */}
            <div className="group/location">
              <p className="text-gray-400 text-sm mb-1 flex items-center">
                <svg className="w-4 h-4 mr-1 group-hover/location:scale-110 transition-transform duration-300" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M5.05 4.05a7 7 0 119.9 9.9L10 18.9l-4.95-4.95a7 7 0 010-9.9zM10 11a2 2 0 100-4 2 2 0 000 4z" clipRule="evenodd"/>
                </svg>
                To
              </p>
              <p className="text-lg font-semibold group-hover:text-[var(--electric-blue)] transition-colors duration-300">{flight.destination}</p>
              <p className="text-sm text-gray-300">{formatTime(flight.arrival_time)}</p>
            </div>
          </div>

          <div className="mt-3 text-gray-400 text-sm flex items-center">
            <svg className="w-4 h-4 mr-1" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M6 2a1 1 0 00-1 1v1H4a2 2 0 00-2 2v10a2 2 0 002 2h12a2 2 0 002-2V6a2 2 0 00-2-2h-1V3a1 1 0 10-2 0v1H7V3a1 1 0 00-1-1zm0 5a1 1 0 000 2h8a1 1 0 100-2H6z" clipRule="evenodd"/>
            </svg>
            {formatDate(flight.departure_time)}
          </div>
        </div>

        {/* Price and Book Button */}
        <div className="flex flex-col items-end gap-3">
          <div className="text-right">
            <p className="text-gray-400 text-sm mb-1 flex items-center justify-end">
              <svg className="w-4 h-4 mr-1" fill="currentColor" viewBox="0 0 20 20">
                <path d="M8.433 7.418c.155-.103.346-.196.567-.267v1.698a2.305 2.305 0 01-.567-.267C8.07 8.34 8 8.114 8 8c0-.114.07-.34.433-.582zM11 12.849v-1.698c.22.071.412.164.567.267.364.243.433.468.433.582 0 .114-.07.34-.433.582a2.305 2.305 0 01-.567.267z"/>
                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-13a1 1 0 10-2 0v.092a4.535 4.535 0 00-1.676.662C6.602 6.234 6 7.009 6 8c0 .99.602 1.765 1.324 2.246.48.32 1.054.545 1.676.662v1.941c-.391-.127-.68-.317-.843-.504a1 1 0 10-1.51 1.31c.562.649 1.413 1.076 2.353 1.253V15a1 1 0 102 0v-.092a4.535 4.535 0 001.676-.662C13.398 13.766 14 12.991 14 12c0-.99-.602-1.765-1.324-2.246A4.535 4.535 0 0011 9.092V7.151c.391.127.68.317.843.504a1 1 0 101.511-1.31c-.563-.649-1.413-1.076-2.354-1.253V5z" clipRule="evenodd"/>
              </svg>
              Price
            </p>
            <p className="text-3xl font-bold text-white group-hover:text-[var(--electric-blue)] transition-colors duration-300">{formatPrice(flight.price)}</p>
          </div>

          <button
            onClick={() => onBookNow(flight)}
            disabled={flight.available_seats === 0}
            className={`relative px-6 py-3 text-white font-semibold rounded-lg transition-all duration-300 overflow-hidden ${
              flight.available_seats === 0 
                ? 'bg-gray-600 cursor-not-allowed opacity-50' 
                : 'bg-gradient-to-r from-[var(--electric-blue)] to-[var(--purple)] hover:shadow-lg hover:shadow-blue-500/50 hover:scale-105 active:scale-95'
            }`}
          >
            <span className="relative z-10 flex items-center">
              {flight.available_seats === 0 ? (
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
                  Book Now
                </>
              )}
            </span>
            {flight.available_seats > 0 && (
              <div className="absolute inset-0 bg-white opacity-0 group-hover:opacity-20 transition-opacity duration-300"></div>
            )}
          </button>
        </div>
      </div>
    </div>
  );
};

export default FlightCard;
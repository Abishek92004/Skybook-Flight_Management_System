import { useState, useEffect } from 'react';
import { fetchSeatMap } from '../services/api';

const SeatMap = ({ flightId, totalSeats, onSeatSelect }) => {
  const [seatMap, setSeatMap] = useState(null);
  const [selectedSeat, setSelectedSeat] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [hoveredSeat, setHoveredSeat] = useState(null);

  const columns = ['A', 'B', 'C', 'D', 'E', 'F'];
  const rows = Math.ceil(totalSeats / 6);

  useEffect(() => {
    loadSeatMap();
  }, [flightId]);

  const loadSeatMap = async () => {
    setLoading(true);
    setError(null);
    
    try {
      const data = await fetchSeatMap(flightId);
      setSeatMap(data);
    } catch (err) {
      setError(err.message || 'Failed to load seat map');
      console.error('Error fetching seat map:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleSeatClick = (seatNumber) => {
    // Check if seat is booked
    if (seatMap && seatMap.booked_seats.includes(seatNumber)) {
      return; // Don't allow selecting booked seats
    }

    // Toggle selection
    const newSelection = selectedSeat === seatNumber ? null : seatNumber;
    setSelectedSeat(newSelection);
    
    if (onSeatSelect) {
      onSeatSelect(newSelection);
    }
  };

  const getSeatClass = (seatNumber) => {
    const isBooked = seatMap && seatMap.booked_seats.includes(seatNumber);
    const isSelected = selectedSeat === seatNumber;
    const isHovered = hoveredSeat === seatNumber;

    if (isSelected) {
      return 'bg-[var(--electric-blue)] border-[var(--electric-blue)] cursor-pointer hover:bg-[var(--electric-blue)]/80 shadow-lg shadow-[var(--electric-blue)]/50 scale-110 animate-pulse';
    }
    if (isBooked) {
      return 'bg-red-500 bg-opacity-30 border-red-400 cursor-not-allowed opacity-60 hover:opacity-80';
    }
    if (isHovered) {
      return 'bg-green-400 border-green-300 cursor-pointer scale-105 shadow-lg shadow-green-400/50 animate-bounce';
    }
    return 'bg-green-500 bg-opacity-30 border-green-400 cursor-pointer hover:bg-green-400 hover:bg-opacity-50 hover:scale-105 hover:shadow-md hover:shadow-green-400/30 transition-all duration-300';
  };

  const getSeatIcon = (seatNumber) => {
    const isBooked = seatMap && seatMap.booked_seats.includes(seatNumber);
    const isSelected = selectedSeat === seatNumber;

    if (isSelected) {
      return (
        <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" className="text-white">
          <path d="M21,7L9,19L3.5,13.5L4.91,12.09L9,16.17L19.59,5.59L21,7Z"/>
        </svg>
      );
    }
    if (isBooked) {
      return (
        <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" className="text-red-300">
          <path d="M12,2C17.53,2 22,6.47 22,12C22,17.53 17.53,22 12,22C6.47,22 2,17.53 2,12C2,6.47 6.47,2 12,2M15.59,7L12,10.59L8.41,7L7,8.41L10.59,12L7,15.59L8.41,17L12,13.41L15.59,17L17,15.59L13.41,12L17,8.41L15.59,7Z"/>
        </svg>
      );
    }
    return (
      <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" className="text-green-300">
        <path d="M4,8A4,4 0 0,1 8,4H16A4,4 0 0,1 20,8V16A4,4 0 0,1 16,20H8A4,4 0 0,1 4,16V8M8,6A2,2 0 0,0 6,8V16A2,2 0 0,0 8,18H16A2,2 0 0,0 18,16V8A2,2 0 0,0 16,6H8Z"/>
      </svg>
    );
  };

  if (loading) {
    return (
      <div className="text-center text-white py-8">
        <div className="inline-block animate-spin rounded-full h-8 w-8 border-t-2 border-b-2 border-[var(--electric-blue)] mb-2"></div>
        <p className="animate-pulse">Loading seat map...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="text-center text-red-300 py-8 glass-card p-4">
        <svg width="48" height="48" viewBox="0 0 24 24" fill="currentColor" className="mx-auto mb-2 animate-bounce">
          <path d="M12,2L13.09,8.26L22,9L17,14L18.18,22L12,19L5.82,22L7,14L2,9L10.91,8.26L12,2Z"/>
        </svg>
        <p>⚠️ {error}</p>
      </div>
    );
  }

  return (
    <div className="seat-map">
      <div className="mb-6">
        <div className="flex items-center space-x-2 mb-4">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor" className="text-[var(--electric-blue)]">
            <path d="M4,8A4,4 0 0,1 8,4H16A4,4 0 0,1 20,8V16A4,4 0 0,1 16,20H8A4,4 0 0,1 4,16V8M8,6A2,2 0 0,0 6,8V16A2,2 0 0,0 8,18H16A2,2 0 0,0 18,16V8A2,2 0 0,0 16,6H8Z"/>
          </svg>
          <h3 className="text-xl font-semibold text-white">Select Your Seat</h3>
        </div>
        
        <div className="flex gap-6 text-sm flex-wrap">
          <div className="flex items-center gap-2 hover:scale-105 transition-transform duration-300 cursor-pointer">
            <div className="w-6 h-6 bg-green-500 bg-opacity-30 border border-green-400 rounded flex items-center justify-center">
              <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" className="text-green-300">
                <path d="M4,8A4,4 0 0,1 8,4H16A4,4 0 0,1 20,8V16A4,4 0 0,1 16,20H8A4,4 0 0,1 4,16V8M8,6A2,2 0 0,0 6,8V16A2,2 0 0,0 8,18H16A2,2 0 0,0 18,16V8A2,2 0 0,0 16,6H8Z"/>
              </svg>
            </div>
            <span className="text-gray-300">Available</span>
          </div>
          <div className="flex items-center gap-2 hover:scale-105 transition-transform duration-300 cursor-pointer">
            <div className="w-6 h-6 bg-[var(--electric-blue)] border border-[var(--electric-blue)] rounded flex items-center justify-center">
              <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" className="text-white">
                <path d="M21,7L9,19L3.5,13.5L4.91,12.09L9,16.17L19.59,5.59L21,7Z"/>
              </svg>
            </div>
            <span className="text-gray-300">Selected</span>
          </div>
          <div className="flex items-center gap-2 hover:scale-105 transition-transform duration-300 cursor-pointer">
            <div className="w-6 h-6 bg-red-500 bg-opacity-30 border border-red-400 rounded flex items-center justify-center">
              <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" className="text-red-300">
                <path d="M12,2C17.53,2 22,6.47 22,12C22,17.53 17.53,22 12,22C6.47,22 2,17.53 2,12C2,6.47 6.47,2 12,2M15.59,7L12,10.59L8.41,7L7,8.41L10.59,12L7,15.59L8.41,17L12,13.41L15.59,17L17,15.59L13.41,12L17,8.41L15.59,7Z"/>
              </svg>
            </div>
            <span className="text-gray-300">Booked</span>
          </div>
        </div>
      </div>

      {/* Airplane Front Indicator */}
      <div className="text-center mb-4">
        <div className="inline-flex items-center space-x-2 text-gray-400 text-sm">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor" className="text-[var(--electric-blue)]">
            <path d="M21,16V14L13,9V7A1,1 0 0,0 12,6A1,1 0 0,0 11,7V9L3,14V16L11,13.5V19L8,20.5V22L12,21L16,22V20.5L13,19V13.5L21,16Z"/>
          </svg>
          <span>Front of Aircraft</span>
        </div>
      </div>

      <div className="grid gap-2 max-w-md mx-auto" style={{ gridTemplateColumns: `repeat(${columns.length}, minmax(0, 1fr))` }}>
        {/* Column Headers */}
        {columns.map(col => (
          <div key={`header-${col}`} className="text-center text-gray-400 font-semibold pb-2 hover:text-[var(--electric-blue)] transition-colors duration-300">
            {col}
          </div>
        ))}

        {/* Seat Grid */}
        {Array.from({ length: rows }).map((_, rowIdx) => (
          columns.map(col => {
            const seatNumber = `${rowIdx + 1}${col}`;
            const seatIndex = rowIdx * 6 + columns.indexOf(col);
            
            // Don't render seats beyond total_seats
            if (seatIndex >= totalSeats) {
              return <div key={seatNumber} className="aspect-square"></div>;
            }

            const isBooked = seatMap && seatMap.booked_seats.includes(seatNumber);

            return (
              <button
                key={seatNumber}
                onClick={() => handleSeatClick(seatNumber)}
                onMouseEnter={() => !isBooked && setHoveredSeat(seatNumber)}
                onMouseLeave={() => setHoveredSeat(null)}
                disabled={isBooked}
                className={`aspect-square border-2 rounded-lg flex flex-col items-center justify-center text-white font-semibold transition-all duration-300 ${getSeatClass(seatNumber)}`}
                title={isBooked ? 'Seat is already booked' : `Select seat ${seatNumber}`}
              >
                <div className="text-xs mb-1">{getSeatIcon(seatNumber)}</div>
                <div className="text-xs">{seatNumber}</div>
              </button>
            );
          })
        ))}
      </div>

      {selectedSeat && (
        <div className="mt-6 text-center glass-card p-4 animate-fadeIn">
          <div className="flex items-center justify-center space-x-2">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor" className="text-[var(--electric-blue)] animate-pulse">
              <path d="M21,7L9,19L3.5,13.5L4.91,12.09L9,16.17L19.59,5.59L21,7Z"/>
            </svg>
            <p className="text-white text-lg">
              Selected Seat: <span className="font-bold text-[var(--electric-blue)]">{selectedSeat}</span>
            </p>
          </div>
        </div>
      )}

      {hoveredSeat && !selectedSeat && (
        <div className="mt-6 text-center">
          <p className="text-gray-300 text-sm animate-pulse">
            Hover over seat: <span className="font-bold text-green-400">{hoveredSeat}</span>
          </p>
        </div>
      )}
    </div>
  );
};

export default SeatMap;

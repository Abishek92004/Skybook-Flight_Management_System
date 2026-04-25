import { useRef } from 'react';
import { QRCodeSVG } from 'qrcode.react';
import html2canvas from 'html2canvas';

const QRTicket = ({ booking }) => {
  const ticketRef = useRef(null);

  // Format datetime to readable format
  const formatDateTime = (datetime) => {
    const date = new Date(datetime);
    return date.toLocaleString('en-IN', {
      day: 'numeric',
      month: 'short',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
      hour12: true
    });
  };

  const downloadTicket = async () => {
    if (!ticketRef.current) return;

    try {
      const canvas = await html2canvas(ticketRef.current, {
        backgroundColor: '#1a0a2e',
        scale: 2
      });
      
      const link = document.createElement('a');
      link.download = `ticket-${booking.id}.png`;
      link.href = canvas.toDataURL('image/png');
      link.click();
    } catch (error) {
      console.error('Error downloading ticket:', error);
    }
  };

  return (
    <div className="flex flex-col items-center gap-6">
      {/* Ticket Display */}
      <div 
        ref={ticketRef} 
        className="glass-card p-8 max-w-md w-full"
        style={{ minWidth: '400px' }}
      >
        <div className="text-center mb-6">
          <h2 className="text-3xl font-bold text-white mb-2">Boarding Pass</h2>
          <div className="h-1 w-20 bg-gradient-to-r from-blue-500 to-purple-500 mx-auto rounded-full"></div>
        </div>

        {/* Flight Details */}
        <div className="space-y-4 mb-6">
          <div className="flex justify-between items-center">
            <div>
              <p className="text-gray-400 text-sm">Flight</p>
              <p className="text-white text-xl font-bold">{booking.flight.code}</p>
            </div>
            <div className="text-right">
              <p className="text-gray-400 text-sm">Seat</p>
              <p className="text-white text-xl font-bold">{booking.seat_number}</p>
            </div>
          </div>

          <div className="border-t border-gray-600 pt-4">
            <p className="text-gray-400 text-sm mb-1">Passenger</p>
            <p className="text-white text-lg font-semibold">{booking.passenger_name}</p>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <p className="text-gray-400 text-sm">From</p>
              <p className="text-white font-semibold">{booking.flight.origin}</p>
            </div>
            <div>
              <p className="text-gray-400 text-sm">To</p>
              <p className="text-white font-semibold">{booking.flight.destination}</p>
            </div>
          </div>

          <div>
            <p className="text-gray-400 text-sm">Departure</p>
            <p className="text-white font-semibold">{formatDateTime(booking.flight.departure_time)}</p>
          </div>

          <div className="border-t border-gray-600 pt-4">
            <p className="text-gray-400 text-sm">Booking ID</p>
            <p className="text-white font-mono text-sm">{booking.id}</p>
          </div>
        </div>

        {/* QR Code */}
        <div className="flex justify-center bg-white p-4 rounded-lg">
          <QRCodeSVG 
            value={booking.id.toString()} 
            size={200}
            level="H"
            includeMargin={true}
          />
        </div>

        <p className="text-center text-gray-400 text-xs mt-4">
          Scan this QR code at the airport
        </p>
      </div>

      {/* Download Button */}
      <button
        onClick={downloadTicket}
        className="glass-button px-8 py-3 text-white font-semibold rounded-lg transition-all duration-300 hover:glow-blue"
      >
        Download Ticket
      </button>
    </div>
  );
};

export default QRTicket;

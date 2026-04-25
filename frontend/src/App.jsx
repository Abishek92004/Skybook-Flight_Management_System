import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar';
import Hero from './components/Hero';
import FlightCard from './components/FlightCard';
import BookingList from './components/BookingList';
import BookingModal from './components/BookingModal';
import { fetchFlights } from './services/api';
import './styles/glassmorphism.css';

// Home Page Component
const HomePage = () => {
  const [flights, setFlights] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchCriteria, setSearchCriteria] = useState({});
  const [selectedFlight, setSelectedFlight] = useState(null);
  const [isModalOpen, setIsModalOpen] = useState(false);

  // Fetch flights based on search criteria
  const loadFlights = async (criteria = {}) => {
    setLoading(true);
    setError(null);
    
    try {
      const data = await fetchFlights(criteria);
      setFlights(data);
    } catch (err) {
      setError(err.message || 'Failed to load flights');
      console.error('Error fetching flights:', err);
    } finally {
      setLoading(false);
    }
  };

  // Load flights on component mount
  useEffect(() => {
    loadFlights();
  }, []);

  // Handle search criteria changes
  const handleSearch = (criteria) => {
    setSearchCriteria(criteria);
    loadFlights(criteria);
  };

  // Handle book now button click
  const handleBookNow = (flight) => {
    setSelectedFlight(flight);
    setIsModalOpen(true);
  };

  const handleCloseModal = () => {
    setIsModalOpen(false);
    setSelectedFlight(null);
    // Reload flights to get updated availability
    loadFlights(searchCriteria);
  };

  return (
    <div className="container mx-auto px-4 pt-24 pb-8">
      {/* Hero Section with Search */}
      <Hero onSearch={handleSearch} />

      {/* Flight Results */}
      <div className="mt-8">
        {loading && (
          <div className="text-center text-white text-xl">
            <div className="inline-block animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-400 mb-4"></div>
            <p>Loading flights...</p>
          </div>
        )}

        {error && (
          <div className="glass-card p-6 bg-red-500 bg-opacity-20 border-red-400 text-center">
            <p className="text-red-300 text-lg">⚠️ {error}</p>
          </div>
        )}

        {!loading && !error && flights.length === 0 && (
          <div className="glass-card p-8 text-center">
            <p className="text-gray-300 text-lg">No flights found matching your criteria</p>
          </div>
        )}

        {!loading && !error && flights.length > 0 && (
          <div className="space-y-4">
            <h2 className="text-2xl font-bold text-white mb-4">
              Available Flights ({flights.length})
            </h2>
            {flights.map(flight => (
              <FlightCard 
                key={flight.id} 
                flight={flight} 
                onBookNow={handleBookNow}
              />
            ))}
          </div>
        )}
      </div>

      {/* Booking Modal */}
      {selectedFlight && (
        <BookingModal
          flight={selectedFlight}
          isOpen={isModalOpen}
          onClose={handleCloseModal}
        />
      )}
    </div>
  );
};

const BookingsPage = () => <BookingList />;

function App() {
  return (
    <Router>
      <div className="animated-background">
        {/* Floating Orbs */}
        <div className="floating-orb floating-orb-1"></div>
        <div className="floating-orb floating-orb-2"></div>
        <div className="floating-orb floating-orb-3"></div>

        {/* Navbar */}
        <Navbar />

        {/* Routes */}
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/bookings" element={<BookingsPage />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;

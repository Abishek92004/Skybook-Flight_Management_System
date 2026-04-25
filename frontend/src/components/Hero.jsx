import React, { useState } from 'react';
import SkyBookLogo from './SkyBookLogo';

const Hero = ({ onSearch }) => {
  const [searchCriteria, setSearchCriteria] = useState({
    origin: '',
    destination: '',
    date: ''
  });

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    const updatedCriteria = {
      ...searchCriteria,
      [name]: value
    };
    setSearchCriteria(updatedCriteria);
    
    // Call onSearch with updated criteria
    onSearch(updatedCriteria);
  };

  const cities = [
    'Chennai',
    'Mumbai',
    'Delhi',
    'Bengaluru',
    'Hyderabad',
    'Kolkata'
  ];

  return (
    <div className="hero-section mb-12">
      <div className="text-center mb-8">
        <div className="flex items-center justify-center mb-6">
          <SkyBookLogo size="xl" className="mr-4" />
          <div>
            <h1 className="text-5xl font-bold text-white mb-2">
              Welcome to <span className="text-[var(--electric-blue)]">SkyBook</span>
            </h1>
            <p className="text-lg text-gray-300">
              Fly Beyond Limits
            </p>
          </div>
        </div>
        <p className="text-xl text-gray-300">
          Search and book flights across India with real-time availability
        </p>
      </div>

      <div className="glass-card p-8 max-w-4xl mx-auto hover:shadow-2xl hover:shadow-blue-500/20 transition-all duration-300">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {/* Origin Input */}
          <div className="form-group group">
            <label htmlFor="origin" className="block text-white font-semibold mb-2 flex items-center">
              <svg className="w-5 h-5 mr-2 text-[var(--electric-blue)] group-hover:scale-110 transition-transform duration-300" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M5.05 4.05a7 7 0 119.9 9.9L10 18.9l-4.95-4.95a7 7 0 010-9.9zM10 11a2 2 0 100-4 2 2 0 000 4z" clipRule="evenodd"/>
              </svg>
              From
            </label>
            <select
              id="origin"
              name="origin"
              value={searchCriteria.origin}
              onChange={handleInputChange}
              className="w-full px-4 py-3 rounded-lg bg-white bg-opacity-10 border border-white border-opacity-20 text-white focus:outline-none focus:ring-2 focus:ring-[var(--electric-blue)] focus:border-transparent hover:bg-opacity-20 transition-all duration-300"
            >
              <option value="" className="bg-gray-800">All Cities</option>
              {cities.map(city => (
                <option key={city} value={city} className="bg-gray-800">
                  {city}
                </option>
              ))}
            </select>
          </div>

          {/* Destination Input */}
          <div className="form-group group">
            <label htmlFor="destination" className="block text-white font-semibold mb-2 flex items-center">
              <svg className="w-5 h-5 mr-2 text-[var(--electric-blue)] group-hover:scale-110 transition-transform duration-300" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M5.05 4.05a7 7 0 119.9 9.9L10 18.9l-4.95-4.95a7 7 0 010-9.9zM10 11a2 2 0 100-4 2 2 0 000 4z" clipRule="evenodd"/>
              </svg>
              To
            </label>
            <select
              id="destination"
              name="destination"
              value={searchCriteria.destination}
              onChange={handleInputChange}
              className="w-full px-4 py-3 rounded-lg bg-white bg-opacity-10 border border-white border-opacity-20 text-white focus:outline-none focus:ring-2 focus:ring-[var(--electric-blue)] focus:border-transparent hover:bg-opacity-20 transition-all duration-300"
            >
              <option value="" className="bg-gray-800">All Cities</option>
              {cities.map(city => (
                <option key={city} value={city} className="bg-gray-800">
                  {city}
                </option>
              ))}
            </select>
          </div>

          {/* Date Input */}
          <div className="form-group group">
            <label htmlFor="date" className="block text-white font-semibold mb-2 flex items-center">
              <svg className="w-5 h-5 mr-2 text-[var(--electric-blue)] group-hover:scale-110 transition-transform duration-300" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M6 2a1 1 0 00-1 1v1H4a2 2 0 00-2 2v10a2 2 0 002 2h12a2 2 0 002-2V6a2 2 0 00-2-2h-1V3a1 1 0 10-2 0v1H7V3a1 1 0 00-1-1zm0 5a1 1 0 000 2h8a1 1 0 100-2H6z" clipRule="evenodd"/>
              </svg>
              Date
            </label>
            <input
              type="date"
              id="date"
              name="date"
              value={searchCriteria.date}
              onChange={handleInputChange}
              className="w-full px-4 py-3 rounded-lg bg-white bg-opacity-10 border border-white border-opacity-20 text-white focus:outline-none focus:ring-2 focus:ring-[var(--electric-blue)] focus:border-transparent hover:bg-opacity-20 transition-all duration-300"
            />
          </div>
        </div>
      </div>
    </div>
  );
};

export default Hero;
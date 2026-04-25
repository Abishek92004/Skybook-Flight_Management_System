import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import SkyBookLogo from './SkyBookLogo';
import '../styles/glassmorphism.css';

const Navbar = () => {
  const location = useLocation();

  return (
    <nav className="glass-card fixed top-0 left-0 right-0 z-50 mx-4 mt-4 hover:shadow-2xl hover:shadow-blue-500/20 transition-all duration-300">
      <div className="container mx-auto px-6 py-4">
        <div className="flex items-center justify-between">
          {/* Logo/Brand */}
          <Link to="/" className="flex items-center space-x-3 group">
            <SkyBookLogo size="md" />
            <div className="flex flex-col">
              <span className="text-2xl font-bold text-white group-hover:text-[var(--electric-blue)] transition-all duration-300 tracking-wide">
                SkyBook
              </span>
              <span className="text-xs text-gray-300 group-hover:text-white transition-colors duration-300 -mt-1">
                Fly Beyond Limits
              </span>
            </div>
          </Link>

          {/* Navigation Links */}
          <div className="flex items-center space-x-8">
            <Link
              to="/"
              className={`relative px-4 py-2 rounded-lg font-medium transition-all duration-300 group ${
                location.pathname === '/' 
                  ? 'text-[var(--electric-blue)] bg-white/10' 
                  : 'text-white hover:text-[var(--electric-blue)]'
              }`}
            >
              <span className="flex items-center space-x-2">
                <svg className="w-5 h-5 transition-transform duration-300 group-hover:scale-110" fill="currentColor" viewBox="0 0 20 20">
                  <path d="M10.707 2.293a1 1 0 00-1.414 0l-7 7a1 1 0 001.414 1.414L4 10.414V17a1 1 0 001 1h2a1 1 0 001-1v-2a1 1 0 011-1h2a1 1 0 011 1v2a1 1 0 001 1h2a1 1 0 001-1v-6.586l.293.293a1 1 0 001.414-1.414l-7-7z"/>
                </svg>
                <span>Home</span>
              </span>
              <div className="absolute inset-0 rounded-lg bg-gradient-to-r from-[var(--electric-blue)] to-[var(--purple)] opacity-0 group-hover:opacity-20 transition-opacity duration-300"></div>
            </Link>
            
            <Link
              to="/bookings"
              className={`relative px-4 py-2 rounded-lg font-medium transition-all duration-300 group ${
                location.pathname === '/bookings' 
                  ? 'text-[var(--electric-blue)] bg-white/10' 
                  : 'text-white hover:text-[var(--electric-blue)]'
              }`}
            >
              <span className="flex items-center space-x-2">
                <svg className="w-5 h-5 transition-transform duration-300 group-hover:scale-110" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M6 2a2 2 0 00-2 2v12a2 2 0 002 2h8a2 2 0 002-2V4a2 2 0 00-2-2H6zm1 2a1 1 0 000 2h6a1 1 0 100-2H7zm6 7a1 1 0 011 1v3a1 1 0 11-2 0v-3a1 1 0 011-1zm-3 3a1 1 0 100 2h.01a1 1 0 100-2H10zm-4 1a1 1 0 011-1h.01a1 1 0 110 2H7a1 1 0 01-1-1zm1-4a1 1 0 100 2h.01a1 1 0 100-2H7zm2 0a1 1 0 100 2h.01a1 1 0 100-2H9zm2 0a1 1 0 100 2h.01a1 1 0 100-2H11z" clipRule="evenodd"/>
                </svg>
                <span>My Bookings</span>
              </span>
              <div className="absolute inset-0 rounded-lg bg-gradient-to-r from-[var(--electric-blue)] to-[var(--purple)] opacity-0 group-hover:opacity-20 transition-opacity duration-300"></div>
            </Link>
          </div>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;
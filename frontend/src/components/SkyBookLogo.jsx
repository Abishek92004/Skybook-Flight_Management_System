import React from 'react';

const SkyBookLogo = ({ className = "", size = "md" }) => {
  const sizeClasses = {
    sm: "w-8 h-8",
    md: "w-12 h-12", 
    lg: "w-16 h-16",
    xl: "w-20 h-20"
  };

  return (
    <div className={`${sizeClasses[size]} ${className} relative group cursor-pointer`}>
      <svg
        viewBox="0 0 100 100"
        className="w-full h-full transition-all duration-500 group-hover:scale-110 group-hover:rotate-3"
        xmlns="http://www.w3.org/2000/svg"
      >
        {/* Gradient Definitions */}
        <defs>
          <linearGradient id="skyGradient" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stopColor="#00d4ff" />
            <stop offset="50%" stopColor="#7c3aed" />
            <stop offset="100%" stopColor="#3b82f6" />
          </linearGradient>
          <linearGradient id="planeGradient" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stopColor="#ffffff" />
            <stop offset="100%" stopColor="#e0e7ff" />
          </linearGradient>
          <filter id="glow">
            <feGaussianBlur stdDeviation="3" result="coloredBlur"/>
            <feMerge> 
              <feMergeNode in="coloredBlur"/>
              <feMergeNode in="SourceGraphic"/>
            </feMerge>
          </filter>
        </defs>

        {/* Background Circle with Glow */}
        <circle
          cx="50"
          cy="50"
          r="45"
          fill="url(#skyGradient)"
          className="transition-all duration-500 group-hover:r-48"
          filter="url(#glow)"
        />

        {/* Airplane Icon */}
        <g transform="translate(50,50)" className="transition-all duration-700 group-hover:scale-125">
          {/* Airplane Body */}
          <path
            d="M-15,-2 L15,0 L12,3 L-12,1 Z"
            fill="url(#planeGradient)"
            className="transition-all duration-500 group-hover:translate-x-1"
          />
          
          {/* Wings */}
          <path
            d="M-8,-8 L8,-3 L5,0 L-5,-5 Z"
            fill="url(#planeGradient)"
            className="transition-all duration-500 group-hover:rotate-12"
          />
          <path
            d="M-8,8 L8,3 L5,0 L-5,5 Z"
            fill="url(#planeGradient)"
            className="transition-all duration-500 group-hover:-rotate-12"
          />
          
          {/* Tail */}
          <path
            d="M-15,-2 L-20,-5 L-18,-1 L-20,3 Z"
            fill="url(#planeGradient)"
            className="transition-all duration-500 group-hover:scale-110"
          />

          {/* Contrail Effect */}
          <g className="opacity-0 group-hover:opacity-100 transition-opacity duration-700">
            <path
              d="M-25,0 Q-35,-2 -45,0 Q-35,2 -25,0"
              fill="none"
              stroke="#ffffff"
              strokeWidth="1"
              opacity="0.6"
            />
            <path
              d="M-30,0 Q-40,-1 -50,0 Q-40,1 -30,0"
              fill="none"
              stroke="#00d4ff"
              strokeWidth="0.5"
              opacity="0.4"
            />
          </g>
        </g>

        {/* Sparkle Effects */}
        <g className="opacity-0 group-hover:opacity-100 transition-all duration-1000">
          <circle cx="25" cy="25" r="1" fill="#ffffff" className="animate-pulse">
            <animate attributeName="r" values="1;2;1" dur="2s" repeatCount="indefinite"/>
          </circle>
          <circle cx="75" cy="30" r="1.5" fill="#00d4ff" className="animate-pulse">
            <animate attributeName="r" values="1.5;3;1.5" dur="1.5s" repeatCount="indefinite"/>
          </circle>
          <circle cx="70" cy="75" r="1" fill="#7c3aed" className="animate-pulse">
            <animate attributeName="r" values="1;2.5;1" dur="1.8s" repeatCount="indefinite"/>
          </circle>
        </g>
      </svg>
    </div>
  );
};

export default SkyBookLogo;
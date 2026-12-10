import React from "react";

export const NeuralBrainLogo: React.FC<{ size?: number; className?: string }> = ({
  size = 36,
  className = "",
}) => (
  <svg
    width={size}
    height={size}
    viewBox="0 0 64 64"
    fill="none"
    xmlns="http://www.w3.org/2000/svg"
    className={className}
    aria-label="MINDTRACE Neural Brain Logo"
  >
    <defs>
      <linearGradient id="mtBrainGrad" x1="8" y1="8" x2="56" y2="56" gradientUnits="userSpaceOnUse">
        <stop offset="0%" stopColor="#22D3EE" />
        <stop offset="50%" stopColor="#3B82F6" />
        <stop offset="100%" stopColor="#8B5CF6" />
      </linearGradient>
    </defs>
    <circle cx="32" cy="32" r="29" stroke="url(#mtBrainGrad)" strokeWidth="1.5" strokeOpacity="0.45" />
    <path
      d="M31 15C24 15 19 19.5 19 25C16.5 26.5 15 29.2 15 32.2C15 36.2 18 39.5 21.8 40C23 44 26.5 47 31 47V15Z"
      stroke="url(#mtBrainGrad)"
      strokeWidth="2"
      strokeLinejoin="round"
    />
    <path
      d="M33 15C40 15 45 19.5 45 25C47.5 26.5 49 29.2 49 32.2C49 36.2 46 39.5 42.2 40C41 44 37.5 47 33 47V15Z"
      stroke="url(#mtBrainGrad)"
      strokeWidth="2"
      strokeLinejoin="round"
    />
    <path d="M23 25L29 29L24 35" stroke="#22D3EE" strokeWidth="1.6" strokeLinecap="round" />
    <path d="M41 25L35 29L40 35" stroke="#C084FC" strokeWidth="1.6" strokeLinecap="round" />
    <circle cx="23" cy="25" r="2" fill="#22D3EE" />
    <circle cx="29" cy="29" r="2" fill="#3B82F6" />
    <circle cx="24" cy="35" r="2" fill="#22D3EE" />
    <circle cx="41" cy="25" r="2" fill="#C084FC" />
    <circle cx="35" cy="29" r="2" fill="#8B5CF6" />
    <circle cx="40" cy="35" r="2" fill="#C084FC" />
    <path d="M32 47V53" stroke="url(#mtBrainGrad)" strokeWidth="2" strokeLinecap="round" />
  </svg>
);

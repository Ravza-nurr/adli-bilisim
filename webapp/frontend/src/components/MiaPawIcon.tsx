import React from 'react';

interface MiaPawIconProps {
  className?: string;
}

/**
 * Mia'nın pati izi – logo ve köşe detayı için sade vektör ikon.
 */
export const MiaPawIcon: React.FC<MiaPawIconProps> = ({ className = 'w-5 h-5' }) => {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="currentColor"
      className={className}
      aria-hidden="true"
    >
      {/* 4 küçük parmak yastığı */}
      <ellipse cx="6.2" cy="8.4" rx="1.65" ry="2.25" transform="rotate(-18 6.2 8.4)" />
      <ellipse cx="10.0" cy="5.7" rx="1.6" ry="2.35" transform="rotate(-6 10.0 5.7)" />
      <ellipse cx="14.2" cy="5.7" rx="1.6" ry="2.35" transform="rotate(6 14.2 5.7)" />
      <ellipse cx="17.8" cy="8.4" rx="1.65" ry="2.25" transform="rotate(18 17.8 8.4)" />
      {/* Ana pati yastığı */}
      <path d="M12 10.6c-2.6 0-4.95 2.05-5.35 4.45-.3 1.85.95 3.45 2.8 3.45 1.05 0 1.7-.45 2.55-.45.85 0 1.5.45 2.55.45 1.85 0 3.1-1.6 2.8-3.45-.4-2.4-2.75-4.45-5.35-4.45Z" />
    </svg>
  );
};

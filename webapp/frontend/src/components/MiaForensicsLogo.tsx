import React from 'react';

interface MiaForensicsLogoProps {
  className?: string;
}

/**
 * MiaForensics ana logosu:
 * Adli bilişim tarama/büyüteç çerçevesi, steganalizi temsil eden piksel ızgarası
 * ve içine zarifçe entegre edilmiş küçük Mia pati izi.
 */
export const MiaForensicsLogo: React.FC<MiaForensicsLogoProps> = ({ className = 'w-6 h-6' }) => {
  return (
    <svg
      viewBox="0 0 32 32"
      fill="none"
      className={className}
      aria-hidden="true"
    >
      {/* Piksel / gizli veri matrisi (steganaliz) */}
      <rect x="6" y="6" width="3.5" height="3.5" rx="0.7" fill="#526B45" opacity="0.75" />
      <rect x="11" y="6" width="3.5" height="3.5" rx="0.7" fill="#D5E3B5" opacity="0.45" />
      <rect x="6" y="11" width="3.5" height="3.5" rx="0.7" fill="#D5E3B5" opacity="0.45" />
      <rect x="16" y="6" width="3.5" height="3.5" rx="0.7" fill="#A6C64A" opacity="0.85" />

      {/* Adli bilişim büyüteç / tarama halkası */}
      <circle
        cx="14.5"
        cy="14.5"
        r="9"
        stroke="#E9ECE5"
        strokeWidth="1.9"
      />
      {/* Büyüteç sapı */}
      <path
        d="M21.2 21.2L26.8 26.8"
        stroke="#A6C64A"
        strokeWidth="2.4"
        strokeLinecap="round"
      />

      {/* Büyüteç içine entegre küçük Mia pati izi */}
      <g fill="#A6C64A">
        <ellipse cx="11.8" cy="12.7" rx="0.75" ry="1.05" transform="rotate(-16 11.8 12.7)" />
        <ellipse cx="13.5" cy="11.5" rx="0.7" ry="1.1" transform="rotate(-5 13.5 11.5)" />
        <ellipse cx="15.5" cy="11.5" rx="0.7" ry="1.1" transform="rotate(5 15.5 11.5)" />
        <ellipse cx="17.2" cy="12.7" rx="0.75" ry="1.05" transform="rotate(16 17.2 12.7)" />
        <path d="M14.5 13.7c-1.25 0-2.35.95-2.55 2.05-.14.85.45 1.6 1.32 1.6.5 0 .82-.22 1.23-.22.41 0 .73.22 1.23.22.87 0 1.46-.75 1.32-1.6-.2-1.1-1.3-2.05-2.55-2.05Z" />
      </g>
    </svg>
  );
};

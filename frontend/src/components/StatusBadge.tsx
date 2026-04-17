/**
 * StatusBadge Component - displays image/phrase approval status
 */

import React from 'react';
import type { ImageStatus } from '../types';

interface StatusBadgeProps {
  status: ImageStatus;
  score?: number;
}

const statusConfig: Record<ImageStatus, { bg: string; text: string; icon: string; label: string }> = {
  generated: {
    bg: 'bg-blue-50',
    text: 'text-blue-700',
    icon: '⭐',
    label: 'Generado',
  },
  approved_manual: {
    bg: 'bg-green-50',
    text: 'text-green-700',
    icon: '✓',
    label: 'Aprobado Manual',
  },
  approved_ai: {
    bg: 'bg-emerald-50',
    text: 'text-emerald-700',
    icon: '✓✓',
    label: 'Aprobado IA',
  },
  rejected_manual: {
    bg: 'bg-red-50',
    text: 'text-red-700',
    icon: '✗',
    label: 'Rechazado',
  },
  rejected_ai: {
    bg: 'bg-orange-50',
    text: 'text-orange-700',
    icon: '⚠',
    label: 'No Aprobado IA',
  },
  regenerated: {
    bg: 'bg-purple-50',
    text: 'text-purple-700',
    icon: '↻',
    label: 'Regenerado',
  },
  loading_approval: {
    bg: 'bg-yellow-50',
    text: 'text-yellow-700',
    icon: '⏳',
    label: 'Evaluando...',
  },
  loading_regeneration: {
    bg: 'bg-yellow-50',
    text: 'text-yellow-700',
    icon: '⏳',
    label: 'Regenerando...',
  },
  error: {
    bg: 'bg-red-50',
    text: 'text-red-700',
    icon: '❌',
    label: 'Error',
  },
};

export const StatusBadge: React.FC<StatusBadgeProps> = ({ status, score }) => {
  const config = statusConfig[status];

  return (
    <div className={`inline-flex items-center gap-2 px-3 py-1 rounded-full ${config.bg} ${config.text}`}>
      <span className="text-sm font-semibold">{config.icon}</span>
      <span className="text-sm font-medium">{config.label}</span>
      {score !== undefined && status.includes('approved') && (
        <span className="text-xs font-semibold">{score}%</span>
      )}
    </div>
  );
};

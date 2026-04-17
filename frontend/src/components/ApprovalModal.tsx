/**
 * ApprovalModal Component - shows AI approval evaluation results
 */

import React from 'react';
import type { ApprovalAIResponse } from '../types';

interface ApprovalModalProps {
  isOpen: boolean;
  approval: ApprovalAIResponse | null;
  isLoading: boolean;
  onClose: () => void;
  onRegenerate: () => void;
  phraseText: string;
}

export const ApprovalModal: React.FC<ApprovalModalProps> = ({
  isOpen,
  approval,
  isLoading,
  onClose,
  onRegenerate,
  phraseText,
}) => {
  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg shadow-xl max-w-md w-full">
        {/* Header */}
        <div className="px-6 py-4 border-b border-gray-200">
          <h2 className="text-lg font-bold text-gray-900">
            Evaluación de IA
          </h2>
          <p className="text-sm text-gray-500 mt-1">"{phraseText}"</p>
        </div>

        {/* Loading */}
        {isLoading && (
          <div className="px-6 py-12 text-center">
            <div className="inline-block animate-spin">
              <svg className="w-8 h-8 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M14 10l-2 1m0 0l-2-1m2 1v2.5M20 7v10a2 2 0 01-2 2H6a2 2 0 01-2-2V7m14 0V5a2 2 0 00-2-2H6a2 2 0 00-2 2v2m14 0h2M4 7h2m12 0h-2" />
              </svg>
            </div>
            <p className="text-gray-600 mt-4">Evaluando imagen...</p>
          </div>
        )}

        {/* Content */}
        {!isLoading && approval && (
          <div className="px-6 py-4">
            {/* Status */}
            <div className="mb-4">
              {approval.approved ? (
                <div className="flex items-center gap-2 p-3 bg-green-50 rounded-lg">
                  <span className="text-2xl">✓</span>
                  <div>
                    <p className="font-semibold text-green-900">Imagen Aprobada</p>
                    <p className="text-sm text-green-700">Puntuación: {approval.score}%</p>
                  </div>
                </div>
              ) : (
                <div className="flex items-center gap-2 p-3 bg-red-50 rounded-lg">
                  <span className="text-2xl">⚠</span>
                  <div>
                    <p className="font-semibold text-red-900">Imagen No Aprobada</p>
                    <p className="text-sm text-red-700">Puntuación: {approval.score}%</p>
                  </div>
                </div>
              )}
            </div>

            {/* Summary */}
            <div className="mb-4">
              <p className="text-sm font-semibold text-gray-700 mb-2">Análisis:</p>
              <p className="text-sm text-gray-600 bg-gray-50 p-3 rounded-lg">
                {approval.summary}
              </p>
            </div>

            {/* Reasons */}
            {approval.reasons.length > 0 && (
              <div className="mb-4">
                <p className="text-sm font-semibold text-gray-700 mb-2">
                  {approval.approved ? 'Puntos positivos:' : 'Razones:'}
                </p>
                <ul className="space-y-2">
                  {approval.reasons.map((reason, idx) => (
                    <li key={idx} className="text-sm text-gray-600 flex gap-2">
                      <span className="text-blue-500 font-bold">•</span>
                      {reason}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}

        {/* Actions */}
        <div className="px-6 py-4 bg-gray-50 rounded-b-lg flex gap-3">
          <button
            onClick={onClose}
            className="flex-1 px-4 py-2 bg-gray-200 text-gray-900 rounded-lg font-medium hover:bg-gray-300 transition"
          >
            Cerrar
          </button>
          {approval && !approval.approved && (
            <button
              onClick={onRegenerate}
              className="flex-1 px-4 py-2 bg-blue-600 text-white rounded-lg font-medium hover:bg-blue-700 transition"
            >
              Regenerar
            </button>
          )}
        </div>
      </div>
    </div>
  );
};

/**
 * PhraseImageCard Component - displays phrase + image + approval actions
 */

import React, { useState } from 'react';
import { StatusBadge } from './StatusBadge';
import { ApprovalModal } from './ApprovalModal';
import { apiService } from '../services/api';
import type {
  Phrase,
  Image,
  ImageStatus,
  ApprovalAIResponse,
  PhraseImageCardProps,
} from '../types';

export const PhraseImageCard: React.FC<PhraseImageCardProps> = ({
  index,
  phrase,
  image,
  jobId,
  clientContext,
  onStatusChange,
  onImageUpdate,
}) => {
  const [cardStatus, setCardStatus] = useState<ImageStatus>(image.status);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [showApprovalModal, setShowApprovalModal] = useState(false);
  const [approvalData, setApprovalData] = useState<ApprovalAIResponse | null>(null);
  const [approvalLoading, setApprovalLoading] = useState(false);

  const isLoading = loading || cardStatus.includes('loading');
  const isApproved =
    cardStatus === 'approved_manual' || cardStatus === 'approved_ai';
  const isRejected =
    cardStatus === 'rejected_manual' || cardStatus === 'rejected_ai';

  /**
   * Handle manual approval
   */
  const handleApproveManual = async () => {
    try {
      setLoading(true);
      setError(null);

      await apiService.approveManual({
        item_type: 'image',
        item_id: image.image_id,
        approved: true,
      });

      const newStatus: ImageStatus = 'approved_manual';
      setCardStatus(newStatus);
      onStatusChange(image.image_id, newStatus);
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Error al aprobar';
      setError(message);
    } finally {
      setLoading(false);
    }
  };

  /**
   * Handle AI approval evaluation
   */
  const handleApproveWithAI = async () => {
    try {
      setApprovalLoading(true);
      setError(null);
      setCardStatus('loading_approval');
      onStatusChange(image.image_id, 'loading_approval');

      const approval = await apiService.approveWithAI({
        job_id: jobId,
        phrase_id: phrase.phrase_id,
        image_id: image.image_id,
        phrase_text: phrase.text,
        client_context: clientContext,
      });

      setApprovalData(approval);
      setShowApprovalModal(true);

      if (approval.approved) {
        const newStatus: ImageStatus = 'approved_ai';
        setCardStatus(newStatus);
        onStatusChange(image.image_id, newStatus);
      } else {
        const newStatus: ImageStatus = 'rejected_ai';
        setCardStatus(newStatus);
        onStatusChange(image.image_id, newStatus);
      }
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Error en evaluación';
      setError(message);
      setCardStatus('generated');
      onStatusChange(image.image_id, 'generated');
    } finally {
      setApprovalLoading(false);
    }
  };

  /**
   * Handle manual rejection (with option to regenerate)
   */
  const handleReject = () => {
    const newStatus: ImageStatus = 'rejected_manual';
    setCardStatus(newStatus);
    onStatusChange(image.image_id, newStatus);
  };

  /**
   * Handle image regeneration
   */
  const handleRegenerate = async () => {
    try {
      setLoading(true);
      setError(null);
      setCardStatus('loading_regeneration');
      onStatusChange(image.image_id, 'loading_regeneration');
      setShowApprovalModal(false);

      const result = await apiService.regenerateImage({
        job_id: jobId,
        phrase_id: phrase.phrase_id,
        image_id: image.image_id,
        phrase_text: phrase.text,
        client_context: clientContext,
        rejection_reasons: approvalData?.reasons,
      });

      const newStatus: ImageStatus = 'regenerated';
      setCardStatus(newStatus);
      onStatusChange(image.image_id, newStatus);
      onImageUpdate(image.image_id, result.image);
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Error al regenerar';
      setError(message);
      setCardStatus('generated');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      className={`bg-white rounded-lg shadow-lg overflow-hidden transition-all ${
        isApproved ? 'ring-2 ring-green-400' : isRejected ? 'ring-2 ring-red-400' : ''
      }`}
    >
      {/* Header */}
      <div className="bg-gradient-to-r from-blue-500 to-purple-600 text-white px-4 py-3 flex justify-between items-start">
        <h3 className="text-lg font-bold">Frase #{index + 1}</h3>
        <StatusBadge status={cardStatus} score={approvalData?.score} />
      </div>

      {/* Content */}
      <div className="p-4">
        {/* Phrase Info */}
        <div className="mb-4">
          <p className="text-gray-900 font-semibold text-base leading-relaxed">
            "{phrase.text}"
          </p>
          <div className="flex gap-2 mt-2">
            <span className="inline-block px-2 py-1 bg-blue-50 text-blue-700 text-xs rounded font-semibold">
              Tono: {phrase.tone}
            </span>
            <span className="inline-block px-2 py-1 bg-purple-50 text-purple-700 text-xs rounded font-semibold">
              Objetivo: {phrase.objective}
            </span>
          </div>
        </div>

        {/* Image */}
        <div className="mb-4 bg-gray-100 rounded-lg overflow-hidden">
          {isLoading ? (
            <div className="aspect-square flex items-center justify-center">
              <div className="text-center">
                <div className="inline-block animate-spin">
                  <svg
                    className="w-8 h-8 text-blue-600"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"
                    />
                  </svg>
                </div>
                <p className="text-sm text-gray-600 mt-2">
                  {cardStatus === 'loading_approval' && 'Evaluando...'}
                  {cardStatus === 'loading_regeneration' && 'Regenerando...'}
                </p>
              </div>
            </div>
          ) : (
            <img
              src={image.image_url}
              alt={phrase.text}
              className="w-full aspect-square object-cover"
              onError={(e) => {
                (e.target as HTMLImageElement).src =
                  'https://via.placeholder.com/400?text=Error+cargando+imagen';
              }}
            />
          )}
        </div>

        {/* Error Message */}
        {error && (
          <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-lg">
            <p className="text-sm text-red-700 font-semibold">{error}</p>
          </div>
        )}

        {/* Prompt Info */}
        {image.prompt_used && (
          <details className="mb-4 text-xs">
            <summary className="cursor-pointer text-gray-600 font-semibold hover:text-gray-900">
              Ver prompt visual
            </summary>
            <p className="mt-2 text-gray-600 bg-gray-50 p-2 rounded line-clamp-3">
              {image.prompt_used}
            </p>
          </details>
        )}
      </div>

      {/* Actions */}
      <div className="bg-gray-50 px-4 py-4 border-t border-gray-200">
        {!isLoading && !isApproved && !isRejected && (
          <div className="flex gap-2">
            <button
              onClick={handleApproveManual}
              disabled={loading}
              className="flex-1 px-3 py-2 bg-green-500 text-white rounded-lg font-semibold hover:bg-green-600 transition disabled:opacity-50"
              title="Aprueba sin evaluación"
            >
              ✓ Aprobar Manual
            </button>
            <button
              onClick={handleApproveWithAI}
              disabled={loading || approvalLoading}
              className="flex-1 px-3 py-2 bg-blue-500 text-white rounded-lg font-semibold hover:bg-blue-600 transition disabled:opacity-50"
              title="Evalúa con IA"
            >
              🤖 Aprobar IA
            </button>
            <button
              onClick={handleReject}
              disabled={loading}
              className="flex-1 px-3 py-2 bg-red-500 text-white rounded-lg font-semibold hover:bg-red-600 transition disabled:opacity-50"
              title="Rechaza y regenera"
            >
              ✗ Reprobar
            </button>
          </div>
        )}

        {isApproved && (
          <div className="text-center">
            <p className="text-green-700 font-semibold text-sm">✓ Imagen aprobada</p>
          </div>
        )}

        {isRejected && (
          <div className="space-y-2">
            <p className="text-red-700 font-semibold text-sm text-center">
              ✗ Imagen rechazada
            </p>
            <button
              onClick={handleRegenerate}
              disabled={loading}
              className="w-full px-3 py-2 bg-purple-500 text-white rounded-lg font-semibold hover:bg-purple-600 transition disabled:opacity-50"
            >
              ↻ Regenerar imagen
            </button>
          </div>
        )}
      </div>

      {/* Approval Modal */}
      <ApprovalModal
        isOpen={showApprovalModal}
        approval={approvalData}
        isLoading={approvalLoading}
        onClose={() => setShowApprovalModal(false)}
        onRegenerate={handleRegenerate}
        phraseText={phrase.text}
      />
    </div>
  );
};

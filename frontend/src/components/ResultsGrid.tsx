/**
 * ResultsGrid Component - displays all phrase+image cards
 */

import React from 'react';
import { PhraseImageCard } from './PhraseImageCard';
import type { Phrase, Image, ImageStatus } from '../types';

interface ResultsGridProps {
  phrases: Phrase[];
  images: Image[];
  jobId: string;
  clientContext: string;
  onStatusChange: (imageId: string, newStatus: ImageStatus) => void;
  onImageUpdate: (imageId: string, newImage: Image) => void;
}

export const ResultsGrid: React.FC<ResultsGridProps> = ({
  phrases,
  images,
  jobId,
  clientContext,
  onStatusChange,
  onImageUpdate,
}) => {
  if (phrases.length === 0 || images.length === 0) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-500 text-lg">No hay resultados para mostrar</p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-2xl font-bold text-gray-900">
          Resultados de Génesis ({phrases.length} frases)
        </h2>
        <div className="text-sm text-gray-600">
          ID: <code className="bg-gray-100 px-2 py-1 rounded text-xs">{jobId.slice(0, 8)}...</code>
        </div>
      </div>

      {/* Approval Status Summary */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-6 p-4 bg-blue-50 rounded-lg">
        <div className="text-center">
          <p className="text-2xl font-bold text-blue-600">{phrases.length}</p>
          <p className="text-xs text-gray-600">Total</p>
        </div>
        <div className="text-center">
          <p className="text-2xl font-bold text-green-600">
            {images.filter(i => i.status === 'approved_manual' || i.status === 'approved_ai').length}
          </p>
          <p className="text-xs text-gray-600">Aprobadas</p>
        </div>
        <div className="text-center">
          <p className="text-2xl font-bold text-red-600">
            {images.filter(i => i.status.includes('rejected')).length}
          </p>
          <p className="text-xs text-gray-600">Rechazadas</p>
        </div>
        <div className="text-center">
          <p className="text-2xl font-bold text-purple-600">
            {images.filter(i => i.status === 'regenerated').length}
          </p>
          <p className="text-xs text-gray-600">Regeneradas</p>
        </div>
      </div>

      {/* Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {phrases.map((phrase, index) => {
          const associatedImage = images.find((img) => img.phrase_id === phrase.phrase_id);

          if (!associatedImage) {
            return (
              <div
                key={phrase.phrase_id}
                className="bg-white rounded-lg shadow-lg p-4 border-2 border-yellow-300"
              >
                <p className="text-yellow-700 font-semibold">⚠ Imagen no disponible</p>
                <p className="text-sm text-gray-600 mt-2">"{phrase.text}"</p>
              </div>
            );
          }

          return (
            <PhraseImageCard
              key={`${phrase.phrase_id}-${associatedImage.image_id}`}
              index={index}
              phrase={phrase}
              image={associatedImage}
              jobId={jobId}
              clientContext={clientContext}
              onStatusChange={onStatusChange}
              onImageUpdate={onImageUpdate}
            />
          );
        })}
      </div>
    </div>
  );
};

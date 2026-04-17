/**
 * GeneratorPage - Main page component
 */

import React, { useState } from 'react';
import { GenerationForm } from '../components/GenerationForm';
import { ResultsGrid } from '../components/ResultsGrid';
import type { GenerationData, GenerationResponse, Image, ImageStatus } from '../types';

export const GeneratorPage: React.FC = () => {
  const [generationData, setGenerationData] = useState<GenerationData | null>(null);
  const [jobId, setJobId] = useState<string | null>(null);
  const [isGenerating, setIsGenerating] = useState(false);
  const [showResults, setShowResults] = useState(false);

  /**
   * Handle generation completion
   */
  const handleGenerationComplete = (response: GenerationResponse) => {
    if (response.success && response.data) {
      setGenerationData(response.data);
      setJobId(response.job_id || '');
      setShowResults(true);
      window.scrollTo({ top: 0, behavior: 'smooth' });
    }
  };

  /**
   * Update image status
   */
  const handleStatusChange = (imageId: string, newStatus: ImageStatus) => {
    if (generationData) {
      setGenerationData({
        ...generationData,
        images: generationData.images.map((img) =>
          img.image_id === imageId ? { ...img, status: newStatus } : img
        ),
      });
    }
  };

  /**
   * Update image data (e.g., after regeneration)
   */
  const handleImageUpdate = (imageId: string, newImage: Image) => {
    if (generationData) {
      setGenerationData({
        ...generationData,
        images: generationData.images.map((img) =>
          img.image_id === imageId ? newImage : img
        ),
      });
    }
  };

  /**
   * Reset to form
   */
  const handleReset = () => {
    setGenerationData(null);
    setJobId(null);
    setShowResults(false);
    setIsGenerating(false);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
      {/* Header */}
      <header className="bg-black bg-opacity-50 backdrop-blur-sm border-b border-purple-500">
        <div className="max-w-7xl mx-auto px-4 py-6">
          <div className="flex justify-between items-center">
            <div>
              <h1 className="text-3xl font-bold text-white mb-1">
                🎨 Generador de Contenido Publicitario
              </h1>
              <p className="text-purple-300 text-sm">
                Crea frases e imágenes con IA • Aprueba y regenera • Exporta resultados
              </p>
            </div>
            {showResults && (
              <button
                onClick={handleReset}
                className="px-4 py-2 bg-purple-600 text-white rounded-lg font-semibold hover:bg-purple-700 transition"
              >
                ← Nueva Generación
              </button>
            )}
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 py-8">
        {!showResults ? (
          // Form Section
          <div className="mb-8">
            <GenerationForm
              onGenerationComplete={handleGenerationComplete}
              isLoading={isGenerating}
            />
          </div>
        ) : generationData && jobId ? (
          // Results Section
          <div className="space-y-6">
            <ResultsGrid
              phrases={generationData.phrases}
              images={generationData.images}
              jobId={jobId}
              clientContext={
                generationData.phrases
                  .map((p) => p.text)
                  .join(' • ')
              }
              onStatusChange={handleStatusChange}
              onImageUpdate={handleImageUpdate}
            />

            {/* Footer Actions */}
            <div className="flex gap-3 justify-center">
              <button
                onClick={handleReset}
                className="px-6 py-3 bg-gray-700 text-white rounded-lg font-semibold hover:bg-gray-800 transition"
              >
                ↺ Nueva Generación
              </button>
              <button
                onClick={() => {
                  const approved = generationData.images.filter(
                    (img) =>
                      img.status === 'approved_manual' || img.status === 'approved_ai'
                  );
                  if (approved.length > 0) {
                    alert(
                      `✓ ${approved.length} imagen(s) aprobada(s). (Exportación próximamente)`
                    );
                  } else {
                    alert('⚠ Aprueba al menos una imagen antes de exportar');
                  }
                }}
                className="px-6 py-3 bg-green-600 text-white rounded-lg font-semibold hover:bg-green-700 transition"
              >
                📥 Exportar Resultados
              </button>
            </div>
          </div>
        ) : null}
      </main>

      {/* Footer */}
      <footer className="bg-black bg-opacity-50 border-t border-purple-500 mt-16">
        <div className="max-w-7xl mx-auto px-4 py-6 text-center">
          <p className="text-purple-300 text-sm">
            Powered by OpenAI + Freepik • FastAPI Backend
          </p>
        </div>
      </footer>
    </div>
  );
};

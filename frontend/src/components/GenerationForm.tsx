/**
 * GenerationForm Component - initial form for batch generation
 */

import React, { useState } from 'react';
import { apiService } from '../services/api';
import type { GenerationRequest } from '../types';

interface GenerationFormProps {
  onGenerationComplete: (data: any) => void;
  isLoading: boolean;
}

export const GenerationForm: React.FC<GenerationFormProps> = ({
  onGenerationComplete,
  isLoading,
}) => {
  const [formData, setFormData] = useState<GenerationRequest>({
    company_label: 'Yeoo Software',
    num_phrases: 3,
    manual_text: 'Software solutions, VR, Web apps, 3D videogames',
    brand_axes: ['moderno', 'elegante', 'seguro'],
    image_options: {
      aspect_ratio: 'square_1_1',
      style_instructions: 'realista, limpio, publicitario',
    },
  });

  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleInputChange = (
    e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>
  ) => {
    const { name, value } = e.target;
    if (name === 'num_phrases') {
      setFormData({
        ...formData,
        [name]: Math.max(1, Math.min(20, parseInt(value) || 1)),
      });
    } else if (name === 'brand_axes') {
      setFormData({
        ...formData,
        [name]: value
          .split(',')
          .map((s) => s.trim())
          .filter((s) => s.length > 0),
      });
    } else {
      setFormData({
        ...formData,
        [name]: value,
      });
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    if (!formData.company_label.trim()) {
      setError('Por favor ingresa el nombre de la empresa');
      return;
    }

    setLoading(true);

    try {
      const response = await apiService.generateBatch(formData);
      onGenerationComplete(response);
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Error desconocido';
      setError(message);
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setFormData({
      company_label: 'Yeoo Software',
      num_phrases: 3,
      manual_text: 'Software solutions, VR, Web apps, 3D videogames',
      brand_axes: ['moderno', 'elegante', 'seguro'],
      image_options: {
        aspect_ratio: 'square_1_1',
        style_instructions: 'realista, limpio, publicitario',
      },
    });
    setError(null);
  };

  return (
    <form onSubmit={handleSubmit} className="bg-white rounded-lg shadow-lg p-6">
      <h2 className="text-2xl font-bold text-gray-900 mb-6">
        Generador de Contenido Publicitario con IA
      </h2>

      {/* Empresa */}
      <div className="mb-4">
        <label htmlFor="company_label" className="block text-sm font-semibold text-gray-700 mb-2">
          Nombre/Sector de la Empresa *
        </label>
        <input
          type="text"
          id="company_label"
          name="company_label"
          value={formData.company_label}
          onChange={handleInputChange}
          disabled={isLoading || loading}
          placeholder="Ej: Café Premium, Restaurante, Software..."
          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100"
          required
        />
      </div>

      {/* Número de Frases */}
      <div className="mb-4">
        <label htmlFor="num_phrases" className="block text-sm font-semibold text-gray-700 mb-2">
          Número de Frases * <span className="text-gray-500 text-xs">(1-20)</span>
        </label>
        <input
          type="number"
          id="num_phrases"
          name="num_phrases"
          value={formData.num_phrases}
          onChange={handleInputChange}
          disabled={isLoading || loading}
          min="1"
          max="20"
          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100"
        />
      </div>

      {/* Texto Manual */}
      <div className="mb-4">
        <label htmlFor="manual_text" className="block text-sm font-semibold text-gray-700 mb-2">
          Texto Manual (Opcional)
        </label>
        <textarea
          id="manual_text"
          name="manual_text"
          value={formData.manual_text || ''}
          onChange={handleInputChange}
          disabled={isLoading || loading}
          placeholder="Describe tu negocio, productos, servicios..."
          rows={3}
          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100"
        />
        <p className="text-xs text-gray-500 mt-1">
          Ayuda a mejorar la exactitud de las frases generadas
        </p>
      </div>

      {/* Ejes de Marca */}
      <div className="mb-6">
        <label htmlFor="brand_axes" className="block text-sm font-semibold text-gray-700 mb-2">
          Ejes de Marca (Opcional, separados por comas)
        </label>
        <input
          type="text"
          id="brand_axes"
          name="brand_axes"
          value={formData.brand_axes.join(', ')}
          onChange={handleInputChange}
          disabled={isLoading || loading}
          placeholder="Ej: emocional, cercano, moderno"
          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100"
        />
        <p className="text-xs text-gray-500 mt-1">
          Define la personalidad y valores de tu marca
        </p>
      </div>

      {/* Error */}
      {error && (
        <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-lg">
          <p className="text-sm text-red-700 font-semibold">{error}</p>
        </div>
      )}

      {/* Buttons */}
      <div className="flex gap-3">
        <button
          type="submit"
          disabled={isLoading || loading}
          className="flex-1 px-6 py-3 bg-gradient-to-r from-blue-600 to-purple-600 text-white font-bold rounded-lg hover:from-blue-700 hover:to-purple-700 transition disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
        >
          {loading ? (
            <>
              <svg className="w-5 h-5 animate-spin" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
              </svg>
              Generando...
            </>
          ) : (
            '🚀 Generar Frases e Imágenes'
          )}
        </button>
        <button
          type="button"
          onClick={handleReset}
          disabled={isLoading || loading}
          className="px-6 py-3 bg-gray-200 text-gray-900 font-semibold rounded-lg hover:bg-gray-300 transition disabled:opacity-50"
        >
          ↺ Limpiar
        </button>
      </div>

      {/* Info */}
      <p className="text-xs text-gray-500 mt-4 text-center">
        ⏱️ El proceso puede tardar 30-60 segundos dependiendo del número de frases
      </p>
    </form>
  );
};

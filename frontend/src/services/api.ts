/**
 * API Service - handles all communication with backend
 */

import type {
  GenerationRequest,
  GenerationResponse,
  ApprovalManualPayload,
  ApprovalAIPayload,
  ApprovalAIResponse,
  RegenerationPayload,
  RegenerationResponse,
} from '../types';

const API_BASE = 'http://localhost:8000';

class APIService {
  private baseURL = API_BASE;

  /**
   * Generate batch of phrases and images
   */
  async generateBatch(payload: GenerationRequest): Promise<GenerationResponse> {
    const response = await fetch(`${this.baseURL}/api/v1/batch/generate`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
      throw new Error(error.detail || 'Generation failed');
    }

    return response.json();
  }

  /**
   * Approve image manually
   */
  async approveManual(payload: ApprovalManualPayload): Promise<{ success: boolean }> {
    const response = await fetch(`${this.baseURL}/api/v1/approve/manual`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
      throw new Error(error.detail || 'Manual approval failed');
    }

    return response.json();
  }

  /**
   * Approve image with AI evaluation
   */
  async approveWithAI(payload: ApprovalAIPayload): Promise<ApprovalAIResponse> {
    const response = await fetch(`${this.baseURL}/api/v1/approve/ai`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
      throw new Error(error.detail || 'AI approval failed');
    }

    return response.json();
  }

  /**
   * Regenerate image for a phrase
   */
  async regenerateImage(payload: RegenerationPayload): Promise<RegenerationResponse> {
    const response = await fetch(`${this.baseURL}/api/v1/images/regenerate`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
      throw new Error(error.detail || 'Regeneration failed');
    }

    return response.json();
  }

  /**
   * Get job details
   */
  async getJob(jobId: string): Promise<GenerationResponse> {
    const response = await fetch(`${this.baseURL}/api/v1/jobs/${jobId}`);

    if (!response.ok) {
      throw new Error('Failed to fetch job');
    }

    return response.json();
  }

  /**
   * Health check
   */
  async health(): Promise<{ status: string }> {
    const response = await fetch(`${this.baseURL}/health`);
    if (!response.ok) throw new Error('Health check failed');
    return response.json();
  }
}

export const apiService = new APIService();

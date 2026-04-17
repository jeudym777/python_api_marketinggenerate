/**
 * Type definitions for Image Generator application
 */

export interface Phrase {
  phrase_id: string;
  text: string;
  tone: string;
  objective: string;
  status: PhraseStatus;
}

export interface Image {
  image_id: string;
  phrase_id: string;
  prompt_used: string;
  image_url: string;
  status: ImageStatus;
  approval_score?: number;
  approval_reasons?: string[];
  approval_summary?: string;
}

export interface GenerationData {
  phrases: Phrase[];
  images: Image[];
}

export interface GenerationResponse {
  success: boolean;
  message: string;
  data: GenerationData;
  job_id?: string;
}

export interface GenerationRequest {
  company_label: string;
  num_phrases: number;
  manual_text?: string;
  brand_axes?: string[];
  image_options?: {
    aspect_ratio?: string;
    style_instructions?: string;
  };
}

export interface ApprovalManualPayload {
  item_type: 'image' | 'phrase';
  item_id: string;
  approved: boolean;
  comment?: string;
}

export interface ApprovalAIPayload {
  job_id: string;
  phrase_id: string;
  image_id: string;
  phrase_text: string;
  client_context: string;
}

export interface ApprovalAIResponse {
  approved: boolean;
  score: number;
  reasons: string[];
  summary: string;
}

export interface RegenerationPayload {
  job_id: string;
  phrase_id: string;
  image_id: string;
  phrase_text: string;
  client_context: string;
  rejection_reasons?: string[];
}

export interface RegenerationResponse {
  success: boolean;
  image: Image;
}

export type PhraseStatus = 'generated';

export type ImageStatus = 
  | 'generated'
  | 'approved_manual'
  | 'approved_ai'
  | 'rejected_manual'
  | 'rejected_ai'
  | 'regenerated'
  | 'loading_approval'
  | 'loading_regeneration'
  | 'error';

export interface CardState {
  imageStatus: ImageStatus;
  error?: string;
  loading: boolean;
}

export interface PhraseImageCardProps {
  index: number;
  phrase: Phrase;
  image: Image;
  jobId: string;
  clientContext: string;
  onStatusChange: (imageId: string, newStatus: ImageStatus) => void;
  onImageUpdate: (imageId: string, newImage: Image) => void;
}

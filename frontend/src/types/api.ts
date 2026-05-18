export type Role = 'admin' | 'analyst' | 'viewer';

export interface ChatMessage {
  role: 'user' | 'assistant' | 'system';
  content: string;
  created_at?: string;
}

export interface Conversation {
  _id: string;
  title: string;
  created_at: string;
}

export interface ValidationResult {
  valid: boolean;
  errors: string[];
  sanitized_pipeline: Record<string, unknown>[];
}

export interface ReportGenerateResponse {
  workflow_id: string;
  collection: string;
  pipeline: Record<string, unknown>[];
  validation: ValidationResult;
  summary?: string;
}

export interface RagHit {
  document_id: string;
  chunk_id: string;
  score: number;
  text: string;
  source?: string;
  page?: number;
}

export interface TraceItem {
  stage: string;
  payload: Record<string, unknown>;
  elapsed_ms: number;
  created_at: string;
}

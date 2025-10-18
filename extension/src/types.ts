// Типы для API FactChecker

export interface EvidenceItem {
  url: string;
  quote: string;
}

export interface ClaimItem {
  text: string;
  status: 'supported' | 'weak' | 'refuted' | 'not_found';
  evidence: EvidenceItem[];
}

export interface SourceItem {
  url: string;
  title: string;
  reliability: number;
}

export interface EvaluationRequest {
  text: string;
  lang: string;
  max_claims: number;
}

export interface EvaluationResponse {
  confidence: 'high' | 'medium' | 'low';
  claims: ClaimItem[];
  sources: SourceItem[];
  timings_ms: {
    total: number;
    evaluation: number;
  };
}

export interface ExtensionSettings {
  apiUrl: string;
  enabled: boolean;
  maxClaims: number;
  showSources: boolean;
  enableCaching: boolean;
}

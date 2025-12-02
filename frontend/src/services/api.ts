import axios from 'axios';

const API_BASE_URL = 'http://localhost:5001';

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Health check
export const checkHealth = async () => {
  const response = await api.get('/health');
  return response.data;
};

// Get API version
export const getVersion = async () => {
  const response = await api.get('/version');
  return response.data;
};

// Analyze engagement from file paths
export interface AnalyzeRequest {
  video_path: string;
  audio_path: string;
}

export interface EngagementMetrics {
  score: number;
  face_score: number;
  audio_score: number;
  confidence: number;
}

export const analyzeEngagement = async (data: AnalyzeRequest): Promise<EngagementMetrics> => {
  const response = await api.post('/analyze', data);
  return response.data;
};

// Upload and analyze files
export const uploadAndAnalyze = async (videoFile: File, audioFile: File) => {
  const formData = new FormData();
  formData.append('video', videoFile);
  formData.append('audio', audioFile);

  const response = await api.post('/analyze/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });

  return response.data;
};

// Get detailed analysis
export const getDetailedAnalysis = async (data: AnalyzeRequest) => {
  const response = await api.post('/analyze/detailed', data);
  return response.data;
};

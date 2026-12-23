import axios from 'axios'

export const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export const api = axios.create({
  baseURL: API_BASE_URL,
})

export const documentsApi = {
  list: () => api.get('/documents/'),
  get: (id) => api.get(`/documents/${id}`),
  upload: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/documents/upload', formData)
  },
  remove: (id) => api.delete(`/documents/${id}`),
}

export const queryApi = {
  ask: (question, k = 5, minScore = 0.3) =>
    api.post('/query/ask', { question, k, min_score: minScore }),
}

export const visionApi = {
  upload: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/vision/upload', formData)
  },
  compare: (before, after) => {
    const formData = new FormData()
    formData.append('before', before)
    formData.append('after', after)
    return api.post('/vision/compare', formData)
  },
  list: () => api.get('/vision/results'),
  get: (analysisId) => api.get(`/vision/results/${analysisId}`),
}

export const graphApi = {
  entities: (entityType, limit = 100) =>
    api.get('/graph/entities', { params: { entity_type: entityType || undefined, limit } }),
  relationships: (relation, limit = 200) =>
    api.get('/graph/relationships', { params: { relation: relation || undefined, limit } }),
  entity: (entityId, depth = 1) =>
    api.get(`/graph/entity/${encodeURIComponent(entityId)}`, { params: { depth } }),
  buildForDocument: (documentId) => api.post(`/graph/build/${documentId}`),
  clear: () => api.delete('/graph/clear'),
}

export const reportsApi = {
  list: () => api.get('/reports/'),
  get: (reportId) => api.get(`/reports/${reportId}`),
  generate: (payload) => api.post('/reports/generate', payload),
  approve: (reportId, reviewerNotes = '') =>
    api.post(`/reports/${reportId}/approve`, { reviewer_notes: reviewerNotes }),
}

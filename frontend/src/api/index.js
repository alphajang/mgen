/**
 * API client for backend communication.
 * Provides methods for all API endpoints.
 */

import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000
})

// Projects API
export const projectsAPI = {
  create: (formData) => api.post('/projects/', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  }),
  list: () => api.get('/projects/'),
  get: (id) => api.get(`/projects/${id}`),
  delete: (id) => api.delete(`/projects/${id}`)
}

// Step 1 API
export const step1API = {
  optimizeBackground: (data) => api.post('/step1/optimize-background', data),
  generateStoryBible: (projectId, data) => api.post(`/step1/generate-story-bible?project_id=${projectId}`, data)
}

// Step 2 API
export const step2API = {
  generateCharacterSheet: (projectId) => api.post(`/step2/generate-character-sheet?project_id=${projectId}`),
  generateTrainingAssets: (projectId, config) => api.post(`/step2/generate-training-assets?project_id=${projectId}`, config),
  listAssets: (projectId) => api.get(`/step2/assets/${projectId}`)
}

// Step 3 API
export const step3API = {
  startTraining: (projectId, config) => api.post(`/step3/start-training?project_id=${projectId}`, config),
  getTrainingStatus: (projectId) => api.get(`/step3/training-status/${projectId}`)
}

// Step 4 API
export const step4API = {
  generateStoryboard: (projectId, numPages = 30) => api.post(`/step4/generate-storyboard?project_id=${projectId}&num_pages=${numPages}`),
  getStoryboard: (projectId) => api.get(`/step4/storyboard/${projectId}`),
  updateStoryboard: (projectId, storyboard) => api.put(`/step4/storyboard/${projectId}`, storyboard),
  uploadControlImage: (projectId, page, formData) => api.post(`/step4/upload-control-image/${projectId}/${page}`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
}

// Step 5 API
export const step5API = {
  startProduction: (projectId) => api.post(`/step5/start-production?project_id=${projectId}`),
  getProductionStatus: (projectId) => api.get(`/step5/production-status/${projectId}`),
  refineFrame: (projectId, page, data) => api.post(`/step5/refine-frame/${projectId}/${page}`, data)
}

export default api

import service from './index'

export const analysisApi = {
  // 开始分析
  startAnalysis: (projectId: string, config: any) =>
    service.post(`/api/v1/projects/${projectId}/analyze`, config),

  // 获取问题列表（用于配置交叉分析）
  validateCrossConfig: (projectId: string) =>
    service.get(`/api/v1/projects/${projectId}/validate-cross-config`),

  // 获取结果
  getResults: (projectId: string) =>
    service.get(`/api/v1/projects/${projectId}/results`),

  // 下载结果
  downloadDescriptive: (projectId: string) =>
    `/api/v1/projects/${projectId}/download/descriptive`,

  downloadCross: (projectId: string) =>
    `/api/v1/projects/${projectId}/download/cross`,
}

export const reportApi = {
  // 获取报告
  getReport: (projectId: string) =>
    service.get(`/api/v1/projects/${projectId}/report`),

  // 生成报告
  generateReport: (projectId: string, aiConfig: any) =>
    service.post(`/api/v1/projects/${projectId}/generate-report`, { ai_config: aiConfig }),

  // 更新报告
  updateReport: (projectId: string, html: string) =>
    service.put(`/api/v1/projects/${projectId}/report`, { report_html: html }),

  // 下载报告
  downloadReport: (projectId: string, format: string = 'html') =>
    `/api/v1/projects/${projectId}/download/report?format=${format}`,
}

export const configApi = {
  // 保存AI配置
  saveAIConfig: (projectId: string, config: any) =>
    service.post(`/api/v1/projects/${projectId}/ai-config`, config),

  // 获取支持的模型列表
  getSupportedModels: () => service.get('/api/v1/ai/models'),
}

import service from './index'

export const uploadApi = {
  // 上传Excel文件
  uploadExcel: (projectId: string, file: File) => {
    const formData = new FormData()
    formData.append('file', file)
    return service.post(`/api/v1/projects/${projectId}/upload/excel`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },

  // 上传JSON结构文件
  uploadStructure: (projectId: string, file: File) => {
    const formData = new FormData()
    formData.append('file', file)
    return service.post(`/api/v1/projects/${projectId}/upload/structure`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },

  // 预览数据
  previewData: (projectId: string, rows: number = 10) =>
    service.get(`/api/v1/projects/${projectId}/preview`, { params: { rows } }),

  // 获取问卷结构
  getStructure: (projectId: string) =>
    service.get(`/api/v1/projects/${projectId}/structure`),
}

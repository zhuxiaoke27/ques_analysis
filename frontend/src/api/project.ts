import service from './index'
import type { Project } from '@/types'

export const projectApi = {
  // 获取项目列表
  getProjects: () => service.get('/api/v1/projects'),

  // 获取单个项目
  getProject: (id: string) => service.get(`/api/v1/projects/${id}`),

  // 创建项目
  createProject: (data: { name: string; description?: string }) =>
    service.post('/api/v1/projects', data),

  // 删除项目
  deleteProject: (id: string) => service.delete(`/api/v1/projects/${id}`),
}

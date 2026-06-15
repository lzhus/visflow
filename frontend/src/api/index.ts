import axios from 'axios'
import type { OperatorDef, PipelineGraphData, PipelineResult, CameraInfo } from '../types'

const api = axios.create({ baseURL: '/api' })

export async function fetchOperators(): Promise<Record<string, OperatorDef[]>> {
  const { data } = await api.get('/operators/categories')
  return data.categories
}

export async function fetchCameras() {
  const { data } = await api.get('/camera/list')
  return data.cameras
}

export async function openCamera(id: number, w: number, h: number, fps: number) {
  const { data } = await api.post('/camera/open', { camera_id: id, width: w, height: h, fps })
  return data
}

export async function closeCamera() {
  const { data } = await api.post('/camera/close')
  return data
}

export async function fetchCameraInfo(): Promise<CameraInfo> {
  const { data } = await api.get('/camera/info')
  return data
}

export async function runPipeline(graph: PipelineGraphData, inputB64: string): Promise<PipelineResult> {
  const { data } = await api.post('/pipeline/run', { graph, input_b64: inputB64 })
  return data
}

export async function previewNode(graph: PipelineGraphData, nodeId: string, inputB64: string) {
  const { data } = await api.post('/pipeline/preview', { graph, node_id: nodeId, input_b64: inputB64 })
  return data
}

export async function uploadImage(file: File): Promise<{ image_b64: string; width: number; height: number }> {
  const form = new FormData()
  form.append('file', file)
  const { data } = await api.post('/upload', form)
  return data
}

export async function saveProject(name: string, graph: PipelineGraphData) {
  const { data } = await api.post('/projects/save', { name, graph })
  return data
}

export async function loadProject(name: string): Promise<{ graph: PipelineGraphData }> {
  const { data } = await api.get(`/projects/load/${name}`)
  return data
}

export async function listProjects(): Promise<{ name: string; path: string; mtime: number }[]> {
  const { data } = await api.get('/projects/list')
  return data.projects
}

import { defineStore } from 'pinia'
import { ref } from 'vue'
import { fetchCameras, openCamera as apiOpen, closeCamera as apiClose, fetchCameraInfo } from '../api'
import type { CameraInfo } from '../types'

export const useCameraStore = defineStore('camera', () => {
  const cameras = ref<any[]>([])
  const info = ref<CameraInfo>({ open: false })
  const streamUrl = ref('/api/camera/stream')

  async function list() {
    cameras.value = await fetchCameras()
  }

  async function open(id: number, w = 1280, h = 720, fps = 30) {
    await apiOpen(id, w, h, fps)
    info.value = await fetchCameraInfo()
  }

  async function close() {
    await apiClose()
    info.value = { open: false }
  }

  async function refresh() {
    info.value = await fetchCameraInfo()
  }

  return { cameras, info, streamUrl, list, open, close, refresh }
})

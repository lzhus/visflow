<script setup lang="ts">
import { ref, watch, computed } from 'vue'
import { usePipelineStore } from '../../stores/pipeline'
import { useCameraStore } from '../../stores/camera'
import type { RoiData } from '../../types'

const pStore = usePipelineStore()
const cStore = useCameraStore()

const displayMode = ref<'input' | 'preview' | 'node' | 'live'>('input')

const displayImage = computed(() => {
  if (displayMode.value === 'preview') return pStore.previewImage
  if (displayMode.value === 'node' && pStore.selectedNodeId) {
    return pStore.results[pStore.selectedNodeId]?.b64 || ''
  }
  return pStore.inputImageB64
})

// Camera stream
const canvasRef = ref<HTMLCanvasElement | null>(null)
const cameraCanvasRef = ref<HTMLCanvasElement | null>(null)
let ws: WebSocket | null = null

function startCameraStream() {
  const protocol = location.protocol === 'https:' ? 'wss:' : 'ws:'
  ws = new WebSocket(`${protocol}//${location.host}/api/camera/stream`)
  ws.binaryType = 'blob'
  ws.onmessage = (ev) => {
    const blob = ev.data as Blob
    const url = URL.createObjectURL(blob)
    const img = new Image()
    img.onload = () => {
      const canvas = cameraCanvasRef.value
      if (canvas) {
        canvas.width = img.width
        canvas.height = img.height
        canvas.getContext('2d')!.drawImage(img, 0, 0)
      }
      URL.revokeObjectURL(url)
    }
    img.src = url
  }
}

function stopCameraStream() {
  ws?.close()
  ws = null
}

// ROI drawing
const roiMode = ref(false)
const drawing = ref(false)
const roi = ref<RoiData>({ enabled: false, x: 0, y: 0, w: 0, h: 0, shape: 'rect' })
const startPos = ref({ x: 0, y: 0 })

function getCanvasPos(e: MouseEvent) {
  const canvas = canvasRef.value
  if (!canvas) return { x: 0, y: 0 }
  const rect = canvas.getBoundingClientRect()
  return { x: e.clientX - rect.left, y: e.clientY - rect.top }
}

function onMouseDown(e: MouseEvent) {
  if (!roiMode.value) return
  drawing.value = true
  startPos.value = getCanvasPos(e)
}

function onMouseMove(e: MouseEvent) {
  if (!drawing.value || !roiMode.value) return
  const pos = getCanvasPos(e)
  const x = Math.min(startPos.value.x, pos.x)
  const y = Math.min(startPos.value.y, pos.y)
  const w = Math.abs(pos.x - startPos.value.x)
  const h = Math.abs(pos.y - startPos.value.y)
  roi.value = { ...roi.value, x: Math.round(x), y: Math.round(y), w: Math.round(w), h: Math.round(h) }
}

function onMouseUp() {
  if (!drawing.value) return
  drawing.value = false
  if (roi.value.w > 5 && roi.value.h > 5) {
    roi.value.enabled = true
    if (pStore.selectedNodeId) pStore.updateNodeRoi(pStore.selectedNodeId, { ...roi.value })
  }
}

function toggleRoiMode() {
  roiMode.value = !roiMode.value
  if (!roiMode.value) {
    roi.value.enabled = false
    if (pStore.selectedNodeId) pStore.updateNodeRoi(pStore.selectedNodeId, { ...roi.value })
  }
}

// Draw image + ROI overlay
watch([displayImage, roi], () => {
  const canvas = canvasRef.value
  if (!canvas) return
  const ctx = canvas.getContext('2d')!
  if (!displayImage.value) { ctx.clearRect(0, 0, canvas.width, canvas.height); return }

  const img = new Image()
  img.onload = () => {
    canvas.width = img.width
    canvas.height = img.height
    ctx.drawImage(img, 0, 0)
    if (roi.value.enabled) {
      ctx.strokeStyle = '#e94560'
      ctx.lineWidth = 2
      ctx.strokeRect(roi.value.x, roi.value.y, roi.value.w, roi.value.h)
      ctx.fillStyle = 'rgba(233,69,96,0.1)'
      ctx.fillRect(roi.value.x, roi.value.y, roi.value.w, roi.value.h)
    }
  }
  img.src = `data:image/jpeg;base64,${displayImage.value}`
}, { immediate: true })

// Watch for node selection to update ROI from params
watch(() => pStore.selectedNodeId, () => {
  const node = pStore.selectedNode
  if (node?.params?.roi) {
    roi.value = { ...node.params.roi }
  } else {
    roi.value = { enabled: false, x: 0, y: 0, w: 0, h: 0, shape: 'rect' }
  }
})
</script>

<template>
  <div class="image-viewer">
    <div class="viewer-toolbar">
      <div class="tabs">
        <button :class="{ active: displayMode === 'input' }" @click="displayMode = 'input'">原始</button>
        <button :class="{ active: displayMode === 'preview' }" @click="displayMode = 'preview'">结果</button>
        <button v-if="pStore.selectedNodeId" :class="{ active: displayMode === 'node' }" @click="displayMode = 'node'">
          节点预览
        </button>
        <button v-if="pStore.selectedNodeId" :class="{ active: displayMode === 'live' }" @click="displayMode = 'live'">相机</button>
      </div>
      <div class="viewer-actions">
        <button class="btn-sm" :class="{ active: roiMode }" @click="toggleRoiMode">✏️ ROI</button>
        <button class="btn-sm" @click="startCameraStream">📷 开相机</button>
        <button class="btn-sm" @click="stopCameraStream">⏹ 关</button>
      </div>
    </div>
    <div class="viewer-canvas">
      <div v-if="!displayImage && displayMode !== 'live'" class="placeholder">
        上传图片或打开相机开始
      </div>
      <canvas
        v-show="displayMode !== 'live'"
        ref="canvasRef"
        @mousedown="onMouseDown"
        @mousemove="onMouseMove"
        @mouseup="onMouseUp"
        :style="{ cursor: roiMode ? 'crosshair' : 'default' }"
      />
      <canvas v-show="displayMode === 'live'" ref="cameraCanvasRef" />
    </div>
  </div>
</template>

<style scoped>
.image-viewer { height: 100%; display: flex; flex-direction: column; background: #0d0d1a; }
.viewer-toolbar {
  display: flex; justify-content: space-between; align-items: center;
  padding: 4px 8px; background: #16213e; border-bottom: 1px solid #0f3460; flex-shrink: 0;
}
.tabs { display: flex; gap: 2px; }
.tabs button {
  padding: 3px 10px; border: none; background: transparent; color: #888;
  cursor: pointer; font-size: 12px; border-radius: 3px;
}
.tabs button:hover { color: #ccc; }
.tabs button.active { background: #0f3460; color: #e94560; }
.viewer-actions { display: flex; gap: 4px; }
.btn-sm {
  padding: 3px 8px; background: #0f3460; color: #ccc; border: none;
  border-radius: 3px; cursor: pointer; font-size: 11px;
}
.btn-sm:hover { background: #1a5276; }
.btn-sm.active { background: #e94560; }
.viewer-canvas { flex: 1; overflow: auto; display: flex; align-items: center; justify-content: center; }
.viewer-canvas canvas { max-width: 100%; max-height: 100%; object-fit: contain; }
.placeholder { color: #555; font-size: 14px; }
</style>

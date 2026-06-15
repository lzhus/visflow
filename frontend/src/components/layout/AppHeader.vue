<script setup lang="ts">
import { ref } from 'vue'
import { usePipelineStore } from '../../stores/pipeline'
import { useCameraStore } from '../../stores/camera'
import { saveProject, listProjects, uploadImage } from '../../api'

const store = usePipelineStore()
const camStore = useCameraStore()
const showSave = ref(false)
const showLoad = ref(false)
const showBrowser = ref(false)
const projects = ref<{ name: string; mtime: number }[]>([])
const saveName = ref('')
// File browser state
const browsePath = ref('/vol2')
const browseData = ref<any>(null)
const browseLoading = ref(false)

async function handleSave() {
  saveName.value = store.projectName
  showSave.value = true
}

async function handleLoad() {
  projects.value = await listProjects()
  showLoad.value = true
}

async function doSave() {
  await store.save()
  if (saveName.value) store.projectName = saveName.value
  showSave.value = false
}

async function doLoad(name: string) {
  await store.load(name)
  showLoad.value = false
}

function handleFileUpload(e: Event) {
  const input = e.target as HTMLInputElement
  if (!input.files?.length) return
  const file = input.files[0]
  const reader = new FileReader()
  reader.onload = () => {
    store.inputImageB64 = (reader.result as string).split(',')[1]
  }
  reader.readAsDataURL(file)
}

// File browser
async function openBrowser(path?: string) {
  if (path != null) browsePath.value = path
  showBrowser.value = true
  browseLoading.value = true
  try {
    const resp = await fetch(`/api/files/browse?path=${encodeURIComponent(browsePath.value)}`)
    browseData.value = await resp.json()
  } catch (e) {
    browseData.value = { error: '加载失败' }
  }
  browseLoading.value = false
}

async function browseDir(path: string) {
  await openBrowser(path)
}

async function browseUp() {
  if (browseData.value?.parent) await openBrowser(browseData.value.parent)
}

async function selectImage(path: string) {
  try {
    const resp = await fetch(`/api/files/load_image?path=${encodeURIComponent(path)}`)
    const data = await resp.json()
    if (data.image_b64) {
      store.inputImageB64 = data.image_b64
      showBrowser.value = false
    }
  } catch (e) {
    alert('加载图片失败')
  }
}

async function openCamera() {
  try {
    const resp = await fetch('/api/camera/list')
    const data = await resp.json()
    if (data.cameras?.length) {
      await fetch('/api/camera/open', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ camera_id: data.cameras[0].id, width: 1280, height: 720, fps: 30 })
      })
    } else {
      alert('未找到可用相机')
    }
  } catch (e) {
    alert('相机连接失败')
  }
}

async function closeCamera() {
  await fetch('/api/camera/close', { method: 'POST' })
}
</script>

<template>
  <header class="app-header">
    <div class="header-left">
      <span class="logo">🔬 VisFlow</span>
      <span class="project-name">{{ store.projectName }}</span>
    </div>
    <div class="header-center">
      <label class="btn btn-sm" title="上传图片">
        📷 上传
        <input type="file" accept="image/*" @change="handleFileUpload" style="display:none" />
      </label>
      <button class="btn btn-sm" @click="openBrowser()">📁 文件夹</button>
      <button class="btn btn-sm" @click="openCamera">🎥 相机</button>
      <button class="btn btn-sm" @click="closeCamera">⏹ 关</button>
      <button class="btn btn-sm run" @click="store.runPipeline" :disabled="store.isRunning || !store.inputImageB64">
        {{ store.isRunning ? '⏳' : '▶' }} 运行
      </button>
    </div>
    <div class="header-right">
      <button class="btn btn-sm" @click="handleSave">💾 保存</button>
      <button class="btn btn-sm" @click="handleLoad">📂 加载</button>
    </div>
  </header>

  <!-- Save Dialog -->
  <div class="dialog-overlay" v-if="showSave" @click.self="showSave = false">
    <div class="dialog">
      <h3>保存项目</h3>
      <input v-model="saveName" placeholder="项目名称" class="input" />
      <div class="dialog-actions">
        <button class="btn" @click="showSave = false">取消</button>
        <button class="btn btn-primary" @click="doSave">保存</button>
      </div>
    </div>
  </div>

  <!-- Load Dialog -->
  <div class="dialog-overlay" v-if="showLoad" @click.self="showLoad = false">
    <div class="dialog">
      <h3>加载项目</h3>
      <div v-if="projects.length === 0" style="color:#888">暂无项目</div>
      <div v-for="p in projects" :key="p.name" class="project-item" @click="doLoad(p.name)">
        <span>{{ p.name }}</span>
        <span style="color:#888;font-size:12px">{{ new Date(p.mtime * 1000).toLocaleString() }}</span>
      </div>
      <div class="dialog-actions">
        <button class="btn" @click="showLoad = false">取消</button>
      </div>
    </div>
  </div>

  <!-- File Browser Dialog -->
  <div class="dialog-overlay" v-if="showBrowser" @click.self="showBrowser = false">
    <div class="dialog file-browser">
      <h3>📁 选择图片</h3>
      <div class="browser-nav">
        <button class="btn btn-sm" @click="browseUp" :disabled="!browseData?.parent">⬆ 上级</button>
        <span class="browser-path">{{ browsePath }}</span>
      </div>
      <div class="browser-body" v-if="!browseLoading">
        <!-- Directories -->
        <div class="browser-section-label" v-if="browseData?.dirs?.length">📂 文件夹</div>
        <div v-for="d in browseData?.dirs" :key="d.path" class="browser-item dir" @click="browseDir(d.path)">
          📁 {{ d.name }}
        </div>
        <!-- Files -->
        <div class="browser-section-label" v-if="browseData?.files?.length">🖼 图片 ({{ browseData.files.length }})</div>
        <div v-for="f in browseData?.files" :key="f.path" class="browser-item file" @click="selectImage(f.path)">
          🖼 {{ f.name }}
        </div>
        <div v-if="browseData?.error" style="color:#e94560;padding:8px">{{ browseData.error }}</div>
        <div v-if="!browseData?.dirs?.length && !browseData?.files?.length && !browseData?.error" style="color:#888;padding:16px">
          此目录为空
        </div>
      </div>
      <div class="browser-body" v-else style="color:#888;text-align:center;padding:20px">
        加载中...
      </div>
      <div class="dialog-actions">
        <button class="btn" @click="showBrowser = false">关闭</button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.app-header {
  height: 44px; background: #16213e; display: flex; align-items: center; padding: 0 12px;
  gap: 12px; border-bottom: 1px solid #0f3460; flex-shrink: 0;
}
.header-left { display: flex; align-items: center; gap: 8px; margin-right: auto; }
.logo { font-size: 16px; font-weight: 700; color: #e94560; }
.project-name { font-size: 12px; color: #888; }
.header-center { display: flex; gap: 6px; }
.header-right { display: flex; gap: 6px; }
.btn {
  background: #0f3460; color: #e0e0e0; border: 1px solid #1a5276; padding: 5px 12px;
  border-radius: 4px; cursor: pointer; font-size: 13px;
}
.btn:hover { background: #1a5276; }
.btn:disabled { opacity: 0.4; cursor: not-allowed; }
.btn-primary { background: #e94560; border-color: #e94560; }
.btn-sm { padding: 4px 10px; font-size: 12px; }
.run { background: #e94560; border-color: #e94560; }

.dialog-overlay {
  position: fixed; inset: 0; background: rgba(0,0,0,0.6); display: flex;
  align-items: center; justify-content: center; z-index: 1000;
}
.dialog {
  background: #1a1a2e; border: 1px solid #0f3460; border-radius: 8px; padding: 20px;
  min-width: 320px; max-width: 500px;
}
.file-browser { max-width: 550px; max-height: 80vh; display: flex; flex-direction: column; }
.dialog h3 { margin-bottom: 12px; color: #e94560; }
.input {
  width: 100%; padding: 8px; border-radius: 4px; border: 1px solid #0f3460;
  background: #16213e; color: #e0e0e0; font-size: 14px;
}
.dialog-actions { display: flex; gap: 8px; justify-content: flex-end; margin-top: 16px; }
.project-item {
  padding: 8px; border-radius: 4px; cursor: pointer; display: flex; justify-content: space-between;
}
.project-item:hover { background: #0f3460; }

.browser-nav { display: flex; align-items: center; gap: 8px; margin-bottom: 8px; }
.browser-path { font-size: 11px; color: #888; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; flex: 1; }
.browser-body { flex: 1; overflow-y: auto; max-height: 50vh; }
.browser-section-label { font-size: 11px; color: #e94560; padding: 6px 4px 2px; border-top: 1px solid #0f3460; margin-top: 4px; }
.browser-item { padding: 6px 8px; cursor: pointer; border-radius: 3px; font-size: 13px; }
.browser-item:hover { background: #0f3460; }
.browser-item.dir { color: #f39c12; }
</style>

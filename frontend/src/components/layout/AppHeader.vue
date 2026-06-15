<script setup lang="ts">
import { ref } from 'vue'
import { usePipelineStore } from '../../stores/pipeline'
import { saveProject, loadProject, listProjects } from '../../api'
import type { PipelineGraphData } from '../../types'

const store = usePipelineStore()
const showSave = ref(false)
const showLoad = ref(false)
const projects = ref<{ name: string; mtime: number }[]>([])
const saveName = ref('')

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
      <button class="btn btn-sm" @click="store.runPipeline" :disabled="store.isRunning || !store.inputImageB64">
        {{ store.isRunning ? '⏳ 运行中...' : '▶ 运行' }}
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
      <div v-if="projects.length === 0" style="color:#888">暂无保存的项目</div>
      <div v-for="p in projects" :key="p.name" class="project-item" @click="doLoad(p.name)">
        <span>{{ p.name }}</span>
        <span style="color:#888;font-size:12px">{{ new Date(p.mtime * 1000).toLocaleString() }}</span>
      </div>
      <div class="dialog-actions">
        <button class="btn" @click="showLoad = false">取消</button>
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

.dialog-overlay {
  position: fixed; inset: 0; background: rgba(0,0,0,0.6); display: flex;
  align-items: center; justify-content: center; z-index: 1000;
}
.dialog {
  background: #1a1a2e; border: 1px solid #0f3460; border-radius: 8px; padding: 20px;
  min-width: 320px; max-width: 500px;
}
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
</style>

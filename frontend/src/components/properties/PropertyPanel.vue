<script setup lang="ts">
import { ref, watch, computed } from 'vue'
import { usePipelineStore } from '../../stores/pipeline'
import { fetchOperators } from '../../api'
import type { OperatorDef, OperatorParam } from '../../types'

const store = usePipelineStore()
const allDefs = ref<Record<string, OperatorDef[]>>({})

fetchOperators().then(d => allDefs.value = d)

function findDef(operatorName: string): OperatorDef | null {
  for (const defs of Object.values(allDefs.value)) {
    const found = defs.find(d => d.name === operatorName)
    if (found) return found
  }
  return null
}

const operatorDef = computed(() => {
  if (!store.selectedNode) return null
  return findDef(store.selectedNode.operator)
})

const localParams = ref<Record<string, any>>({})
let previewTimer: ReturnType<typeof setTimeout> | null = null

watch(() => store.selectedNodeId, () => {
  if (store.selectedNode?.params) {
    localParams.value = JSON.parse(JSON.stringify(store.selectedNode.params))
  } else {
    localParams.value = {}
  }
}, { immediate: true })

function onParamChange(key: string, value: any) {
  localParams.value[key] = value
  if (store.selectedNodeId) store.updateNodeParam(store.selectedNodeId, key, value)
  // Debounce preview
  if (previewTimer) clearTimeout(previewTimer)
  previewTimer = setTimeout(() => {
    if (store.selectedNodeId && store.inputImageB64) {
      store.previewSelectedNode()
    }
  }, 400)
}

function resetParams() {
  if (!operatorDef.value || !store.selectedNodeId) return
  localParams.value = {}
  for (const p of operatorDef.value.params) {
    localParams.value[p.name] = p.default
    store.updateNodeParam(store.selectedNodeId, p.name, p.default)
  }
}
</script>

<template>
  <div class="property-panel">
    <div class="panel-title">⚙️ 属性</div>

    <div v-if="!store.selectedNode" class="empty-hint">
      点击画布中的节点<br />查看和编辑参数
    </div>

    <template v-else>
      <div class="node-info">
        <span class="node-type">{{ store.selectedNode.label || store.selectedNode.operator }}</span>
        <button class="btn-reset" @click="resetParams">重置</button>
      </div>

      <div v-if="operatorDef" class="params">
        <div v-for="param in operatorDef.params" :key="param.name" class="param-row">
          <label class="param-label" :title="param.description">{{ param.label }}</label>

          <!-- int -->
          <input
            v-if="param.type === 'int'"
            type="number"
            class="param-input"
            :min="param.min"
            :max="param.max"
            :step="param.step || 1"
            :value="localParams[param.name] ?? param.default"
            @input="onParamChange(param.name, ($event.target as any).valueAsNumber)"
          />

          <!-- float -->
          <input
            v-else-if="param.type === 'float' || param.type === 'slider'"
            type="number"
            class="param-input"
            :min="param.min"
            :max="param.max"
            :step="param.step || 0.1"
            :value="localParams[param.name] ?? param.default"
            @input="onParamChange(param.name, parseFloat(($event.target as any).value))"
          />

          <!-- bool -->
          <label v-else-if="param.type === 'bool'" class="switch">
            <input
              type="checkbox"
              :checked="localParams[param.name] ?? param.default"
              @change="onParamChange(param.name, ($event.target as any).checked)"
            />
            <span class="slider"></span>
          </label>

          <!-- select -->
          <select
            v-else-if="param.type === 'select'"
            class="param-select"
            :value="localParams[param.name] ?? param.default"
            @change="onParamChange(param.name, ($event.target as any).value)"
          >
            <option v-for="o in param.options" :key="o" :value="o">{{ o }}</option>
          </select>

          <!-- roi indicator -->
          <span v-else-if="param.type === 'roi'" class="roi-hint">
            {{ localParams[param.name]?.enabled ? '✓ 已设置' : '— 未设置' }}
          </span>
        </div>
      </div>

      <div v-if="store.selectedNodeId && store.results[store.selectedNodeId]" class="result-info">
        <div class="info-row">
          <span>耗时</span>
          <span>{{ store.results[store.selectedNodeId].elapsed }} ms</span>
        </div>
      </div>
    </template>
  </div>
</template>

<style scoped>
.property-panel { padding: 8px; }
.panel-title { font-weight: 600; color: #e94560; font-size: 13px; padding: 4px 0 8px; }
.empty-hint { color: #555; font-size: 12px; text-align: center; padding: 40px 0; line-height: 1.8; }
.node-info { display: flex; justify-content: space-between; align-items: center; padding: 6px 0; border-bottom: 1px solid #0f3460; margin-bottom: 8px; }
.node-type { font-weight: 600; font-size: 13px; }
.btn-reset { background: none; border: 1px solid #555; color: #888; padding: 2px 8px; border-radius: 3px; cursor: pointer; font-size: 11px; }
.btn-reset:hover { border-color: #e94560; color: #e94560; }

.params { display: flex; flex-direction: column; gap: 8px; }
.param-row { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
.param-label { font-size: 12px; color: #aaa; min-width: 60px; flex-shrink: 0; }
.param-input {
  width: 80px; padding: 4px 6px; border-radius: 3px; border: 1px solid #0f3460;
  background: #1a1a2e; color: #e0e0e0; font-size: 12px; text-align: right;
}
.param-select {
  padding: 4px 6px; border-radius: 3px; border: 1px solid #0f3460;
  background: #1a1a2e; color: #e0e0e0; font-size: 12px;
}

.switch { position: relative; display: inline-block; width: 36px; height: 20px; }
.switch input { opacity: 0; width: 0; height: 0; }
.slider {
  position: absolute; cursor: pointer; inset: 0; background: #333; border-radius: 20px; transition: 0.3s;
}
.slider::before {
  content: ''; position: absolute; height: 14px; width: 14px; left: 3px; bottom: 3px;
  background: #ccc; border-radius: 50%; transition: 0.3s;
}
.switch input:checked + .slider { background: #e94560; }
.switch input:checked + .slider::before { transform: translateX(16px); }

.roi-hint { font-size: 11px; color: #888; }

.result-info { margin-top: 12px; padding: 8px; background: #0d0d1a; border-radius: 4px; }
.info-row { display: flex; justify-content: space-between; font-size: 12px; padding: 2px 0; }
.info-row span:first-child { color: #888; }
</style>

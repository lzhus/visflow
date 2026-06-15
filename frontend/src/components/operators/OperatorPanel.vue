<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { fetchOperators } from '../../api'
import type { OperatorDef } from '../../types'

const allDefs = ref<Record<string, OperatorDef[]>>({})
const search = ref('')
const collapsed = ref<Record<string, boolean>>({})

onMounted(async () => {
  allDefs.value = await fetchOperators()
  for (const cat of Object.keys(allDefs.value)) collapsed.value[cat] = false
})

function toggle(cat: string) { collapsed.value[cat] = !collapsed.value[cat] }

function filteredDefs() {
  if (!search.value) return allDefs.value
  const s = search.value.toLowerCase()
  const result: Record<string, OperatorDef[]> = {}
  for (const [cat, defs] of Object.entries(allDefs.value)) {
    const m = defs.filter(d => d.name.includes(s) || d.label.includes(s) || d.description.includes(s))
    if (m.length) result[cat] = m
  }
  return result
}
</script>

<template>
  <div class="operator-panel">
    <div class="panel-title">🔧 算子</div>
    <input v-model="search" class="search-input" placeholder="搜索算子..." />
    <div v-for="(defs, cat) in filteredDefs()" :key="cat" class="category">
      <div class="cat-header" @click="toggle(cat)">
        <span>{{ collapsed[cat] ? '▶' : '▼' }} {{ cat }}</span>
        <span class="cat-count">{{ defs.length }}</span>
      </div>
      <div v-if="!collapsed[cat]" class="cat-items">
        <div
          v-for="d in defs" :key="d.name"
          class="op-item"
          draggable="true"
          @dragstart="(e: DragEvent) => { e.dataTransfer!.setData('operatorName', d.name); e.dataTransfer!.setData('operatorLabel', d.label) }"
        >
          <span class="op-label">{{ d.label }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.operator-panel { padding: 8px; }
.panel-title { font-weight: 600; color: #e94560; font-size: 13px; padding: 4px 0 8px; }
.search-input {
  width: 100%; padding: 6px 8px; border-radius: 4px; border: 1px solid #0f3460;
  background: #1a1a2e; color: #e0e0e0; font-size: 12px; margin-bottom: 8px;
}
.search-input::placeholder { color: #555; }
.category { margin-bottom: 2px; }
.cat-header {
  display: flex; justify-content: space-between; padding: 6px 8px;
  cursor: pointer; font-size: 12px; border-radius: 4px; color: #aaa;
}
.cat-header:hover { background: #0f3460; }
.cat-count { color: #555; font-size: 11px; }
.cat-items { padding-left: 4px; }
.op-item {
  padding: 5px 12px; font-size: 12px; cursor: grab; border-radius: 3px;
  margin: 1px 0; color: #ccc;
}
.op-item:hover { background: #0f3460; color: #e94560; }
.op-item:active { cursor: grabbing; }
</style>

<script setup lang="ts">
import { computed } from 'vue'
import { VueFlow } from '@vue-flow/core'
import { Background } from '@vue-flow/background'
import { Controls } from '@vue-flow/controls'
import '@vue-flow/core/dist/style.css'
import '@vue-flow/core/dist/theme-default.css'
import { usePipelineStore } from '../../stores/pipeline'
import OperatorNode from './OperatorNode.vue'

const store = usePipelineStore()

function onConnect(connection: any) {
  if (connection.source && connection.target) {
    store.addEdge(connection.source, connection.target)
  }
}

function onNodeClick(event: any) {
  store.selectedNodeId = event.node.id
  // 自动预览中间结果
  if (store.results[event.node.id]) {
    store.previewImage = store.results[event.node.id].b64
  } else if (store.inputImageB64) {
    store.previewSelectedNode()
  }
}

function onDrop(event: DragEvent) {
  if (!event.dataTransfer) return
  const name = event.dataTransfer.getData('operatorName')
  const label = event.dataTransfer.getData('operatorLabel')
  if (!name) return
  const bounds = (event.currentTarget as HTMLElement).getBoundingClientRect()
  const position = { x: event.clientX - bounds.left, y: event.clientY - bounds.top }
  store.addNode(name, position, label)
}

const flowNodes = computed(() => store.nodes.map(n => ({
  id: n.id, type: 'operator', position: n.position,
  data: { id: n.id, label: n.label || n.operator, operator: n.operator }
})))
const flowEdges = computed(() => store.edges.map(e => ({
  id: e.id, source: e.source, target: e.target
})))
</script>

<template>
  <div class="pipeline-editor" @drop="onDrop" @dragover.prevent>
    <VueFlow
      :nodes="flowNodes"
      :edges="flowEdges"
      @connect="onConnect"
      @node-click="onNodeClick"
      :node-types="{ operator: OperatorNode }"
      fit-view-on-init
    >
      <Background />
      <Controls />
    </VueFlow>
  </div>
</template>

<style scoped>
.pipeline-editor { flex: 1; position: relative; }
</style>

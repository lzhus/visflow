<script setup lang="ts">
import { Handle, Position } from '@vue-flow/core'

interface Props {
  id: string
  type: string
  data: { id: string; label?: string; operator?: string }
  selected?: boolean
  connectable?: boolean
  position: { x: number; y: number }
  dimensions?: { width: number; height: number }
  dragging?: boolean
  resizing?: boolean
  zIndex?: number
  events?: any
}

const props = defineProps<Props>()
</script>

<template>
  <div class="operator-node">
    <Handle type="target" :position="Position.Top" />
    <div class="node-body">
      <div class="node-label">{{ props.data?.label || props.data?.operator || '' }}</div>
    </div>
    <Handle type="source" :position="Position.Bottom" />
  </div>
</template>

<style scoped>
.operator-node {
  background: #1a1a2e; border: 2px solid #0f3460; border-radius: 8px;
  min-width: 120px; padding: 0; font-size: 12px; color: #e0e0e0;
}
.operator-node:hover { border-color: #e94560; }
.node-body { padding: 8px 14px; }
.node-label { font-weight: 500; text-align: center; }
</style>

<script setup lang="ts">
import AppHeader from './AppHeader.vue'
import OperatorPanel from '../operators/OperatorPanel.vue'
import PipelineEditor from '../pipeline/PipelineEditor.vue'
import PropertyPanel from '../properties/PropertyPanel.vue'
import ImageViewer from '../viewer/ImageViewer.vue'
</script>

<template>
  <div class="main-layout">
    <AppHeader />
    <div class="content">
      <div class="left-panel">
        <OperatorPanel />
      </div>
      <div class="center-panel">
        <PipelineEditor />
        <div class="bottom-viewer">
          <ImageViewer />
        </div>
      </div>
      <div class="right-panel">
        <PropertyPanel />
      </div>
    </div>
  </div>
</template>

<style scoped>
.main-layout { display: flex; flex-direction: column; height: 100vh; }
.content { display: flex; flex: 1; min-height: 0; }
.left-panel { width: 220px; flex-shrink: 0; border-right: 1px solid #0f3460; overflow-y: auto; background: #16213e; }
.center-panel { flex: 1; display: flex; flex-direction: column; min-width: 0; }
.right-panel { width: 280px; flex-shrink: 0; border-left: 1px solid #0f3460; overflow-y: auto; background: #16213e; }
.bottom-viewer { height: 280px; border-top: 1px solid #0f3460; flex-shrink: 0; }
</style>

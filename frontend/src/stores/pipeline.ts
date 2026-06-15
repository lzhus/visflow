import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { PipelineNode, PipelineEdge, PipelineGraphData, RoiData } from '../types'
import { runPipeline as apiRunPipeline, previewNode as apiPreviewNode, saveProject as apiSave, loadProject as apiLoad, listProjects } from '../api'

export const usePipelineStore = defineStore('pipeline', () => {
  const nodes = ref<PipelineNode[]>([])
  const edges = ref<PipelineEdge[]>([])
  const selectedNodeId = ref<string | null>(null)
  const projectName = ref('未命名项目')
  const inputImageB64 = ref('')
  const results = ref<Record<string, { b64: string; elapsed: number }>>({})
  const previewImage = ref('')
  const isRunning = ref(false)

  const selectedNode = computed(() => nodes.value.find(n => n.id === selectedNodeId.value) || null)

  let nodeCounter = 0
  function addNode(operatorName: string, position: { x: number; y: number }, label: string) {
    const id = `node_${++nodeCounter}_${Date.now()}`
    nodes.value.push({ id, operator: operatorName, params: {}, position, label })
    return id
  }

  function removeNode(id: string) {
    nodes.value = nodes.value.filter(n => n.id !== id)
    edges.value = edges.value.filter(e => e.source !== id && e.target !== id)
    if (selectedNodeId.value === id) selectedNodeId.value = null
  }

  function addEdge(source: string, target: string) {
    const id = `edge_${source}_${target}`
    if (edges.value.find(e => e.id === id)) return
    edges.value.push({ id, source, target })
  }

  function removeEdge(id: string) {
    edges.value = edges.value.filter(e => e.id !== id)
  }

  function updateNodeParam(nodeId: string, key: string, value: any) {
    const node = nodes.value.find(n => n.id === nodeId)
    if (node) node.params[key] = value
  }

  function updateNodeRoi(nodeId: string, roi: RoiData) {
    const node = nodes.value.find(n => n.id === nodeId)
    if (node) node.params.roi = roi
  }

  function toGraphData(): PipelineGraphData {
    const ns: Record<string, any> = {}
    nodes.value.forEach(n => {
      ns[n.id] = { operator: n.operator, params: n.params, position: n.position }
    })
    const es = edges.value.map(e => ({
      source: e.source, target: e.target, source_port: 0, target_port: 0
    }))
    return { nodes: ns, edges: es }
  }

  function fromGraphData(data: PipelineGraphData) {
    nodes.value = []
    edges.value = []
    for (const [id, nd] of Object.entries(data.nodes)) {
      nodes.value.push({
        id, operator: nd.operator, params: nd.params || {},
        position: nd.position || { x: 0, y: 0 },
        label: nd.operator
      })
    }
    for (const e of data.edges) {
      edges.value.push({
        id: `edge_${e.source}_${e.target}`,
        source: e.source, target: e.target
      })
    }
  }

  async function runPipeline() {
    if (!inputImageB64.value) return
    isRunning.value = true
    try {
      const data = await apiRunPipeline(toGraphData(), inputImageB64.value)
      results.value = {}
      for (const [id, r] of Object.entries(data.nodes)) {
        results.value[id] = { b64: r.result_b64, elapsed: r.elapsed_ms }
      }
      // 最后一个节点结果作为预览
      const keys = Object.keys(data.nodes)
      if (keys.length) previewImage.value = data.nodes[keys[keys.length - 1]].result_b64
    } finally {
      isRunning.value = false
    }
  }

  async function previewSelectedNode() {
    if (!selectedNodeId.value || !inputImageB64.value) return
    const { result_b64 } = await apiPreviewNode(toGraphData(), selectedNodeId.value, inputImageB64.value)
    previewImage.value = result_b64
  }

  async function save() {
    await apiSave(projectName.value, toGraphData())
  }

  async function load(name: string) {
    const { graph } = await apiLoad(name)
    fromGraphData(graph)
    projectName.value = name
  }

  return {
    nodes, edges, selectedNodeId, projectName, inputImageB64, results, previewImage, isRunning,
    selectedNode, addNode, removeNode, addEdge, removeEdge,
    updateNodeParam, updateNodeRoi, toGraphData, fromGraphData,
    runPipeline, previewSelectedNode, save, load
  }
})

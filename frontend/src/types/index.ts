export interface OperatorParam {
  name: string
  label: string
  type: 'int' | 'float' | 'bool' | 'select' | 'slider' | 'roi'
  default: any
  min?: number
  max?: number
  step?: number
  options?: string[]
  description: string
}

export interface OperatorDef {
  name: string
  label: string
  category: string
  description: string
  params: OperatorParam[]
  inputs: number
  outputs: number
}

export interface RoiData {
  enabled: boolean
  x: number
  y: number
  w: number
  h: number
  shape: 'rect' | 'circle' | 'polygon'
  points?: [number, number][]
}

export interface PipelineNode {
  id: string
  operator: string
  params: Record<string, any>
  position: { x: number; y: number }
  label?: string
}

export interface PipelineEdge {
  id: string
  source: string
  target: string
  sourceHandle?: string
  targetHandle?: string
}

export interface PipelineGraphData {
  nodes: Record<string, any>
  edges: { source: string; target: string; source_port: number; target_port: number }[]
}

export interface NodeResult {
  result_b64: string
  elapsed_ms: number
  shape: number[]
}

export interface PipelineResult {
  nodes: Record<string, NodeResult>
}

export interface CameraInfo {
  open: boolean
  source_type?: string
  source_id?: string
  width?: number
  height?: number
  fps?: number
}

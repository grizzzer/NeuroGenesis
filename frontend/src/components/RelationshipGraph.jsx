import { useEffect, useRef } from 'react'
import * as d3 from 'd3'
import './RelationshipGraph.css'

function affinityColor(val) {
  if (val > 0.3) return '#4caf50'
  if (val > 0) return '#8bc34a'
  if (val > -0.3) return '#ff9800'
  return '#f44336'
}

function RelationshipGraph({ graph, onSelectAgent }) {
  const svgRef = useRef(null)
  const simRef = useRef(null)

  useEffect(() => {
    if (!graph || !svgRef.current) return
    const svg = d3.select(svgRef.current)
    const width = svgRef.current.clientWidth || 400
    const height = svgRef.current.clientHeight || 300

    svg.selectAll('*').remove()

    // Defs for clip-path (rounded avatar images)
    const defs = svg.append('defs')
    defs.append('clipPath')
      .attr('id', 'avatar-clip')
      .append('rect')
      .attr('x', -26).attr('y', -26)
      .attr('width', 52).attr('height', 52)
      .attr('rx', 10).attr('ry', 10)

    const g = svg.append('g')

    // Zoom
    svg.call(d3.zoom().scaleExtent([0.5, 3]).on('zoom', (e) => {
      g.attr('transform', e.transform)
    }))

    const nodes = graph.nodes.map(n => ({ ...n }))
    const links = graph.links.map(l => ({ ...l }))

    const sim = d3.forceSimulation(nodes)
      .force('link', d3.forceLink(links).id(d => d.id).distance(120))
      .force('charge', d3.forceManyBody().strength(-300))
      .force('center', d3.forceCenter(width / 2, height / 2))
      .force('collision', d3.forceCollide().radius(40))

    simRef.current = sim

    // Links
    const link = g.selectAll('.graph-link')
      .data(links).join('line')
      .attr('class', 'graph-link')
      .attr('stroke', d => affinityColor(d.affinity))
      .attr('stroke-width', d => Math.max(1, Math.abs(d.affinity) * 4 + d.interactions * 0.3))
      .attr('stroke-opacity', 0.6)

    // Nodes
    const node = g.selectAll('.graph-node')
      .data(nodes).join('g')
      .attr('class', 'graph-node')
      .style('cursor', 'pointer')
      .on('click', (_, d) => onSelectAgent(d.id))
      .call(d3.drag()
        .on('start', (e, d) => { if (!e.active) sim.alphaTarget(0.3).restart(); d.fx = d.x; d.fy = d.y })
        .on('drag', (e, d) => { d.fx = e.x; d.fy = e.y })
        .on('end', (e, d) => { if (!e.active) sim.alphaTarget(0); d.fx = null; d.fy = null })
      )

    // Node circles (background)
    node.append('circle')
      .attr('r', 28)
      .attr('fill', d => d.color || '#666')
      .attr('fill-opacity', 0.2)
      .attr('stroke', d => d.color || '#666')
      .attr('stroke-width', 2)

    // Avatars: photo (image) or emoji (text)
    node.each(function(d) {
      const el = d3.select(this)
      if (d.avatar_url && d.avatar_url.length > 0) {
        el.append('image')
          .attr('href', `http://localhost:8000${d.avatar_url}`)
          .attr('x', -26).attr('y', -26)
          .attr('width', 52).attr('height', 52)
          .attr('clip-path', 'url(#avatar-clip)')
          .attr('preserveAspectRatio', 'xMidYMid slice')
      } else {
        el.append('text')
          .attr('text-anchor', 'middle')
          .attr('dominant-baseline', 'central')
          .attr('font-size', '24px')
          .text(d.avatar)
      }
    })

    // Names
    node.append('text')
      .attr('text-anchor', 'middle')
      .attr('dy', 42)
      .attr('font-size', '12px')
      .attr('fill', '#fff')
      .attr('font-weight', 'bold')
      .text(d => d.name)

    // Emotion badge
    node.append('text')
      .attr('text-anchor', 'middle')
      .attr('dx', 22)
      .attr('dy', -22)
      .attr('font-size', '14px')
      .text(d => d.emoji)

    sim.on('tick', () => {
      link
        .attr('x1', d => d.source.x).attr('y1', d => d.source.y)
        .attr('x2', d => d.target.x).attr('y2', d => d.target.y)
      node.attr('transform', d => `translate(${d.x},${d.y})`)
    })

    return () => sim.stop()
  }, [graph, onSelectAgent])

  return (
    <div className="relationship-graph panel">
      <h3>🕸 Граф отношений</h3>
      <div className="graph-legend">
        <span className="legend-item"><span className="dot" style={{background:'#4caf50'}}></span>Дружба</span>
        <span className="legend-item"><span className="dot" style={{background:'#ff9800'}}></span>Нейтрально</span>
        <span className="legend-item"><span className="dot" style={{background:'#f44336'}}></span>Вражда</span>
      </div>
      <svg ref={svgRef} className="graph-svg"></svg>
    </div>
  )
}

export default RelationshipGraph

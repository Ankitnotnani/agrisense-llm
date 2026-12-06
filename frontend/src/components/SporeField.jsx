import { useEffect, useRef } from 'react'

/** Ambient canvas: slow-rising luminous spores/pollen over the dark field.
 *  Pure canvas, no assets. Respects prefers-reduced-motion. */
export default function SporeField({ density = 70 }) {
  const canvasRef = useRef(null)

  useEffect(() => {
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    const canvas = canvasRef.current
    const ctx = canvas.getContext('2d')
    let w, h, raf
    const DPR = Math.min(2, window.devicePixelRatio || 1)

    const resize = () => {
      w = canvas.clientWidth
      h = canvas.clientHeight
      canvas.width = w * DPR
      canvas.height = h * DPR
      ctx.setTransform(DPR, 0, 0, DPR, 0, 0)
    }
    resize()
    window.addEventListener('resize', resize)

    const colors = ['52,199,123', '163,230,53', '45,212,191']
    const spores = Array.from({ length: density }, () => ({
      x: Math.random(), y: Math.random(),
      r: 0.6 + Math.random() * 2.1,
      vy: 0.00025 + Math.random() * 0.0007,
      vx: (Math.random() - 0.5) * 0.00025,
      a: 0.12 + Math.random() * 0.5,
      tw: Math.random() * Math.PI * 2,
      c: colors[(Math.random() * colors.length) | 0],
    }))

    const draw = (t) => {
      ctx.clearRect(0, 0, w, h)
      for (const s of spores) {
        s.y -= s.vy
        s.x += s.vx + Math.sin(t / 1600 + s.tw) * 0.00018
        if (s.y < -0.05) { s.y = 1.05; s.x = Math.random() }
        if (s.x < -0.05) s.x = 1.05
        if (s.x > 1.05) s.x = -0.05
        const alpha = s.a * (0.65 + 0.35 * Math.sin(t / 900 + s.tw))
        const px = s.x * w
        const py = s.y * h
        const g = ctx.createRadialGradient(px, py, 0, px, py, s.r * 6)
        g.addColorStop(0, `rgba(${s.c},${alpha})`)
        g.addColorStop(1, `rgba(${s.c},0)`)
        ctx.fillStyle = g
        ctx.beginPath()
        ctx.arc(px, py, s.r * 6, 0, Math.PI * 2)
        ctx.fill()
        ctx.fillStyle = `rgba(235,255,240,${Math.min(1, alpha + 0.2)})`
        ctx.beginPath()
        ctx.arc(px, py, s.r * 0.7, 0, Math.PI * 2)
        ctx.fill()
      }
      raf = requestAnimationFrame(draw)
    }

    if (!reduced) {
      raf = requestAnimationFrame(draw)
    } else {
      draw(0) // one static frame
      cancelAnimationFrame(raf)
    }
    return () => { cancelAnimationFrame(raf); window.removeEventListener('resize', resize) }
  }, [density])

  return <canvas ref={canvasRef} className="spore-field" aria-hidden="true" />
}

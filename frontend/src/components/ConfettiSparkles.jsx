import React, { useEffect, useState } from 'react'



export default function ConfettiSparkles({ trigger }) {
  const [items, setItems] = useState([])

  useEffect(() => {
    if (!trigger) return

    const newParticles = Array.from({ length: 24 }).map((_, i) => ({
      id: `${Date.now()}-${i}`,
      char: PARTICLES[Math.floor(Math.random() * PARTICLES.length)],
      left: Math.random() * 92 + 4, // 4% to 96%
      animationDuration: 1.2 + Math.random() * 1.5,
      delay: Math.random() * 0.4,
      size: 16 + Math.floor(Math.random() * 20),
      rotation: Math.floor(Math.random() * 360),
    }))

    const startTimer = setTimeout(() => {
      setItems(newParticles)
    }, 0)

    const clearTimer = setTimeout(() => {
      setItems([])
    }, 2800)

    return () => {
      clearTimeout(startTimer)
      clearTimeout(clearTimer)
    }
  }, [trigger])

  if (items.length === 0) return null

  return (
    <div className="confetti-container" aria-hidden="true">
      {items.map((p) => (
        <span
          key={p.id}
          className="confetti-particle"
          style={{
            left: `${p.left}%`,
            fontSize: `${p.size}px`,
            animationDuration: `${p.animationDuration}s`,
            animationDelay: `${p.delay}s`,
            transform: `rotate(${p.rotation}deg)`,
          }}
        >
          {p.char}
        </span>
      ))}
    </div>
  )
}

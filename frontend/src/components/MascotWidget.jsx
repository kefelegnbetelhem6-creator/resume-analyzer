import React, { useState } from 'react'

const CUTE_QUOTES = [
  'Purrrr! Your skills are so sparkly today! ✨',
  'Did you know? Adding measurable numbers (like "improved by 35%") makes recruiters swoon! 🐾',
  'Mochi is sending you 100x lucky interview vibes! 🍀💖',
  'You are capable of doing hard things and writing gorgeous code! 🌸',
  'Remember to take a break and sip some sweet tea or boba! 🧋✨',
  'Your dream tech job is waiting for your unique magic! ⭐',
]

export default function MascotWidget({ atsScore, isLoading, hasResult, onTriggerConfetti }) {
  const [isMinimized, setIsMinimized] = useState(false)
  const [petCount, setPetCount] = useState(0)
  const [quoteIndex, setQuoteIndex] = useState(0)
  const [justPetted, setJustPetted] = useState(false)

  function handlePet() {
    setPetCount((prev) => prev + 1)
    setQuoteIndex((prev) => (prev + 1) % CUTE_QUOTES.length)
    setJustPetted(true)
    if (onTriggerConfetti && (petCount + 1) % 5 === 0) {
      onTriggerConfetti()
    }
    setTimeout(() => setJustPetted(false), 900)
  }

  // Determine current contextual message
  let statusMessage = CUTE_QUOTES[quoteIndex]
  let mascotEmoji = '🐱'

  if (isLoading) {
    statusMessage = 'Sniffing out your technical superpowers right meow... 🐾✨'
    mascotEmoji = '🐾'
  } else if (hasResult && atsScore !== undefined) {
    if (atsScore >= 80) {
      statusMessage = `OMG! ${atsScore}/100 ATS Score! You're a certified superstar cutie! 🎉💖`
      mascotEmoji = '😻'
    } else if (atsScore >= 60) {
      statusMessage = `Nice work! ${atsScore}/100 score! Check Mochi's tips below to push it to 90+! 🌸`
      mascotEmoji = '😺'
    } else {
      statusMessage = `Don't worry friend! ${atsScore}/100 is just a starting draft. We can fix it together! 💖`
      mascotEmoji = '😽'
    }
  }

  if (isMinimized) {
    return (
      <button
        type="button"
        className="mascot-bubble-minimized animate-bounce-soft"
        onClick={() => setIsMinimized(false)}
        title="Open Mochi the Career Cat!"
      >
        <span className="mascot-min-emoji">🐱</span>
        <span className="mascot-min-badge">Mochi ✨</span>
      </button>
    )
  }

  return (
    <div className={`mascot-companion-card ${justPetted ? 'mascot-petted' : ''}`}>
      <div className="mascot-top-bar">
        <span className="mascot-title-tag">🌸 Career Companion</span>
        <button
          type="button"
          className="mascot-minimize-btn"
          onClick={() => setIsMinimized(true)}
          title="Minimize Mochi"
        >
          _
        </button>
      </div>

      <div className="mascot-body">
        <button
          type="button"
          className="mascot-avatar-btn"
          onClick={handlePet}
          title="Click to pet Mochi! 💖"
        >
          <div className="mascot-avatar-circle animate-pulse-gentle">
            <span className="mascot-face">{mascotEmoji}</span>
            {justPetted && <span className="mascot-heart-pop">💖</span>}
          </div>
          <span className="mascot-pet-hint">
            {petCount === 0 ? 'Click to pet me! 🐾' : `Pets: ${petCount} 💖`}
          </span>
        </button>

        <div className="mascot-dialogue-wrap">
          <div className="mascot-speech-bubble">
            <p>{statusMessage}</p>
          </div>
          <div className="mascot-actions-row">
            <span className="mascot-subtext">Mochi · AI Career Kitty</span>
            <button
              type="button"
              className="mascot-cheer-btn"
              onClick={handlePet}
            >
              Ask for Cheer ✨
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

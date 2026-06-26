import { useState } from 'react'
import { Star, X, Send } from 'lucide-react'
import { feedbackApi } from '../../services/api'
import type { FeedbackPrompt } from '../../types'

interface Props {
  prompt: FeedbackPrompt
  onClose: () => void
}

export default function FeedbackModal({ prompt, onClose }: Props) {
  const [rating, setRating] = useState(0)
  const [hovered, setHovered] = useState(0)
  const [comment, setComment] = useState('')
  const [correction, setCorrection] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [done, setDone] = useState(false)

  const handleSubmit = async () => {
    if (rating === 0) return
    setSubmitting(true)
    try {
      await feedbackApi.submit({
        action_id: prompt.action_id,
        agent_name: prompt.agent_name,
        rating,
        comment: comment || undefined,
        correction: correction || undefined,
      })
      setDone(true)
      setTimeout(onClose, 1500)
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50 p-4">
      <div className="bg-gray-900 border border-gray-800 rounded-2xl p-6 max-w-md w-full shadow-2xl">
        {done ? (
          <div className="text-center py-6">
            <div className="text-2xl mb-2">✓</div>
            <p className="text-emerald-400 font-medium">Thank you! Your feedback improves future results.</p>
          </div>
        ) : (
          <>
            <div className="flex items-start justify-between mb-4">
              <div>
                <h3 className="text-white font-semibold">Rate this result</h3>
                <p className="text-gray-400 text-sm mt-0.5">{prompt.message}</p>
              </div>
              <button onClick={onClose} className="text-gray-500 hover:text-gray-300">
                <X className="w-5 h-5" />
              </button>
            </div>

            {/* Stars */}
            <div className="flex gap-1 mb-4">
              {[1, 2, 3, 4, 5].map((star) => (
                <button
                  key={star}
                  onMouseEnter={() => setHovered(star)}
                  onMouseLeave={() => setHovered(0)}
                  onClick={() => setRating(star)}
                  className="transition-transform hover:scale-110"
                >
                  <Star
                    className="w-8 h-8"
                    fill={(hovered || rating) >= star ? '#f59e0b' : 'none'}
                    stroke={(hovered || rating) >= star ? '#f59e0b' : '#4b5563'}
                  />
                </button>
              ))}
            </div>

            <textarea
              className="input resize-none mb-3"
              rows={2}
              placeholder="Optional comment..."
              value={comment}
              onChange={(e) => setComment(e.target.value)}
            />

            <textarea
              className="input resize-none mb-4"
              rows={2}
              placeholder="Correction? Paste the improved text here..."
              value={correction}
              onChange={(e) => setCorrection(e.target.value)}
            />

            <button
              onClick={handleSubmit}
              disabled={rating === 0 || submitting}
              className="btn-primary w-full flex items-center justify-center gap-2"
            >
              <Send className="w-4 h-4" />
              {submitting ? 'Sending...' : 'Submit Feedback'}
            </button>
          </>
        )}
      </div>
    </div>
  )
}

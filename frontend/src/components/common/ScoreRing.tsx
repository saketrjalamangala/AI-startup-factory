import { clsx } from 'clsx'

interface Props {
  score: number
  label?: string
  size?: 'sm' | 'md' | 'lg'
}

const SIZE_MAP = {
  sm: { ring: 56, stroke: 4, text: 'text-xs', wrapper: 'w-14 h-14' },
  md: { ring: 72, stroke: 5, text: 'text-sm', wrapper: 'w-18 h-18' },
  lg: { ring: 96, stroke: 6, text: 'text-base', wrapper: 'w-24 h-24' },
}

function scoreColor(score: number) {
  if (score >= 75) return '#10b981' // emerald
  if (score >= 50) return '#f59e0b' // amber
  return '#ef4444' // red
}

export default function ScoreRing({ score, label, size = 'md' }: Props) {
  const { ring, stroke, text, wrapper } = SIZE_MAP[size]
  const radius = (ring - stroke * 2) / 2
  const circumference = 2 * Math.PI * radius
  const offset = circumference - (score / 100) * circumference
  const color = scoreColor(score)

  return (
    <div className={clsx('relative flex items-center justify-center', wrapper)}>
      <svg width={ring} height={ring} className="-rotate-90">
        <circle
          cx={ring / 2}
          cy={ring / 2}
          r={radius}
          fill="none"
          stroke="#1f2937"
          strokeWidth={stroke}
        />
        <circle
          cx={ring / 2}
          cy={ring / 2}
          r={radius}
          fill="none"
          stroke={color}
          strokeWidth={stroke}
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          strokeLinecap="round"
          style={{ transition: 'stroke-dashoffset 0.6s ease' }}
        />
      </svg>
      <div className="absolute text-center">
        <div className={clsx('font-bold text-white', text)}>{Math.round(score)}</div>
        {label && <div className="text-gray-400" style={{ fontSize: '9px' }}>{label}</div>}
      </div>
    </div>
  )
}

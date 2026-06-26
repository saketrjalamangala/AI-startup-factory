import { Shield, ShieldAlert, ShieldCheck } from 'lucide-react'
import { clsx } from 'clsx'
import type { ValidationResult } from '../../types'

interface Props {
  validation: ValidationResult
  compact?: boolean
}

export default function ValidationBadge({ validation, compact = false }: Props) {
  const score = validation.trust_score

  if (compact) {
    return (
      <span
        className={clsx(
          'inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium border',
          validation.passed
            ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20'
            : 'bg-red-500/10 text-red-400 border-red-500/20',
        )}
      >
        {validation.passed ? <ShieldCheck className="w-3 h-3" /> : <ShieldAlert className="w-3 h-3" />}
        {validation.passed ? `Validated ${score}%` : `Issues (${score}%)`}
      </span>
    )
  }

  return (
    <div className={clsx(
      'rounded-xl p-4 border',
      validation.passed ? 'bg-emerald-500/5 border-emerald-500/20' : 'bg-red-500/5 border-red-500/20',
    )}>
      <div className="flex items-center gap-2 mb-2">
        {validation.passed ? (
          <ShieldCheck className="w-4 h-4 text-emerald-400" />
        ) : (
          <ShieldAlert className="w-4 h-4 text-red-400" />
        )}
        <span className={clsx('font-medium text-sm', validation.passed ? 'text-emerald-400' : 'text-red-400')}>
          {validation.passed ? 'Output Validated' : 'Validation Issues Detected'}
        </span>
        <span className="ml-auto text-xs text-gray-400">Trust: {score}%</span>
      </div>

      <div className="grid grid-cols-2 gap-2 text-xs">
        {Object.entries(validation.dimensions).map(([key, val]) => (
          <div key={key} className="flex items-center justify-between text-gray-400">
            <span className="capitalize">{key.replace(/_/g, ' ')}</span>
            <span className={clsx(
              'font-medium',
              typeof val === 'boolean'
                ? val ? 'text-emerald-400' : 'text-red-400'
                : (val as number) >= 70 ? 'text-emerald-400' : 'text-amber-400',
            )}>
              {typeof val === 'boolean' ? (val ? '✓' : '✗') : `${Math.round(val as number)}%`}
            </span>
          </div>
        ))}
      </div>

      {validation.issues.length > 0 && (
        <div className="mt-3 space-y-1">
          {validation.issues.map((issue, i) => (
            <p key={i} className="text-xs text-red-300">{issue}</p>
          ))}
        </div>
      )}
    </div>
  )
}

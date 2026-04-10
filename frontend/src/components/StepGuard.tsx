import { Navigate } from 'react-router-dom'
import type { ReactNode } from 'react'

interface Props {
  condition: boolean
  redirectTo: string
  children: ReactNode
}

export function StepGuard({ condition, redirectTo, children }: Props) {
  if (!condition) return <Navigate to={redirectTo} replace />
  return <>{children}</>
}

import type { ReactNode } from "react"

type BadgeTone = "green" | "gray" | "red" | "amber" | "accent"

const toneClasses: Record<BadgeTone, string> = {
  green: "bg-green-50 text-green-700 ring-green-600/20",
  gray: "bg-slate-100 text-slate-600 ring-slate-500/10",
  red: "bg-red-50 text-red-700 ring-red-600/10",
  amber: "bg-amber-50 text-amber-700 ring-amber-600/20",
  accent: "bg-accent-50 text-accent-700 ring-accent-600/20",
}

export function Badge({ tone = "gray", children }: { tone?: BadgeTone; children: ReactNode }) {
  return (
    <span
      className={`inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium ring-1 ring-inset ${toneClasses[tone]}`}
    >
      {children}
    </span>
  )
}

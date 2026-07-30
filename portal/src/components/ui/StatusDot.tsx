export function StatusDot({ online }: { online: boolean }) {
  return (
    <span className="inline-flex items-center gap-1.5">
      <span className={`h-2 w-2 rounded-full ${online ? "bg-green-500" : "bg-slate-300"}`} />
      <span className={`text-sm ${online ? "text-green-700" : "text-slate-500"}`}>
        {online ? "Online" : "Offline"}
      </span>
    </span>
  )
}

import { Link } from "react-router-dom"
import { Card } from "../components/ui/Card"
import { useResource } from "../lib/useResource"
import type { Device, MediaItem, Playlist } from "../lib/types"

function StatCard({ label, value, to }: { label: string; value: string | number; to: string }) {
  return (
    <Link to={to}>
      <Card className="p-5 transition-shadow hover:shadow-md">
        <p className="text-sm font-medium text-slate-500">{label}</p>
        <p className="mt-1 text-3xl font-semibold text-slate-900">{value}</p>
      </Card>
    </Link>
  )
}

export function Dashboard() {
  const { data: devices } = useResource<Device[]>("/devices/")
  const { data: playlists } = useResource<Playlist[]>("/playlists/")
  const { data: media } = useResource<MediaItem[]>("/media-items/")

  const online = devices?.filter((d) => d.is_online).length ?? 0
  const total = devices?.length ?? 0

  return (
    <div>
      <h1 className="text-2xl font-semibold text-slate-900">Dashboard</h1>
      <p className="mt-1 text-sm text-slate-500">An overview of your signage fleet.</p>

      <div className="mt-6 grid grid-cols-1 gap-4 sm:grid-cols-3">
        <StatCard label="Screens online" value={`${online} / ${total}`} to="/screens" />
        <StatCard label="Playlists" value={playlists?.length ?? "—"} to="/playlists" />
        <StatCard label="Media items" value={media?.length ?? "—"} to="/media" />
      </div>
    </div>
  )
}

import { useState } from "react"
import { Link, useNavigate } from "react-router-dom"
import { api } from "../lib/api"
import { useResource } from "../lib/useResource"
import type { Playlist } from "../lib/types"
import { Button } from "../components/ui/Button"
import { Card } from "../components/ui/Card"
import { Modal } from "../components/ui/Modal"
import { Input } from "../components/ui/Input"

export function Playlists() {
  const { data: playlists, refetch } = useResource<Playlist[]>("/playlists/")
  const navigate = useNavigate()
  const [modalOpen, setModalOpen] = useState(false)
  const [name, setName] = useState("")
  const [saving, setSaving] = useState(false)

  async function handleCreate() {
    setSaving(true)
    try {
      const created = await api.post<Playlist>("/playlists/", { name })
      setModalOpen(false)
      setName("")
      refetch()
      navigate(`/playlists/${created.id}`)
    } finally {
      setSaving(false)
    }
  }

  return (
    <div>
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-slate-900">Playlists</h1>
          <p className="mt-1 text-sm text-slate-500">
            Mix uploaded images and data-driven menu slides in any order.
          </p>
        </div>
        <Button onClick={() => setModalOpen(true)}>New playlist</Button>
      </div>

      <div className="mt-6 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {playlists?.map((playlist) => (
          <Link key={playlist.id} to={`/playlists/${playlist.id}`}>
            <Card className="p-5 transition-shadow hover:shadow-md">
              <p className="font-medium text-slate-900">{playlist.name}</p>
              <p className="mt-1 text-sm text-slate-500">
                {playlist.items.length} item{playlist.items.length === 1 ? "" : "s"}
              </p>
            </Card>
          </Link>
        ))}
        {playlists?.length === 0 && (
          <p className="col-span-full py-12 text-center text-slate-400">No playlists yet.</p>
        )}
      </div>

      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title="New playlist">
        <div className="flex flex-col gap-4">
          <Input
            id="playlist-name"
            label="Name"
            value={name}
            onChange={(e) => setName(e.target.value)}
            required
            autoFocus
          />
          <Button onClick={handleCreate} disabled={saving || !name}>
            {saving ? "Creating..." : "Create playlist"}
          </Button>
        </div>
      </Modal>
    </div>
  )
}

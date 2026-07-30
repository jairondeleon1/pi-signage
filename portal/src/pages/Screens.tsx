import { useState } from "react"
import { api } from "../lib/api"
import { useResource } from "../lib/useResource"
import type { Device, Location, Playlist } from "../lib/types"
import { Button } from "../components/ui/Button"
import { Modal } from "../components/ui/Modal"
import { Input } from "../components/ui/Input"
import { Select } from "../components/ui/Select"
import { StatusDot } from "../components/ui/StatusDot"
import { Table, Thead, Tbody, Tr, Th, Td } from "../components/ui/Table"

export function Screens() {
  const { data: devices, refetch: refetchDevices } = useResource<Device[]>("/devices/")
  const { data: locations, refetch: refetchLocations } = useResource<Location[]>("/locations/")
  const { data: playlists } = useResource<Playlist[]>("/playlists/")

  const [modalOpen, setModalOpen] = useState(false)
  const [editing, setEditing] = useState<Device | null>(null)
  const [name, setName] = useState("")
  const [locationId, setLocationId] = useState("")
  const [playlistId, setPlaylistId] = useState("")
  const [newLocationName, setNewLocationName] = useState("")
  const [saving, setSaving] = useState(false)
  const [createdToken, setCreatedToken] = useState<string | null>(null)

  function openCreate() {
    setEditing(null)
    setName("")
    setLocationId("")
    setPlaylistId("")
    setNewLocationName("")
    setCreatedToken(null)
    setModalOpen(true)
  }

  function openEdit(device: Device) {
    setEditing(device)
    setName(device.name)
    setLocationId(device.location ? String(device.location) : "")
    setPlaylistId(device.playlist ? String(device.playlist) : "")
    setNewLocationName("")
    setCreatedToken(null)
    setModalOpen(true)
  }

  async function handleSave() {
    setSaving(true)
    try {
      let finalLocationId = locationId
      if (newLocationName.trim()) {
        const newLocation = await api.post<Location>("/locations/", { name: newLocationName.trim() })
        finalLocationId = String(newLocation.id)
        refetchLocations()
      }

      const payload = {
        name,
        location: finalLocationId || null,
        playlist: playlistId || null,
      }

      if (editing) {
        await api.patch<Device>(`/devices/${editing.id}/`, payload)
        setModalOpen(false)
      } else {
        const created = await api.post<Device>("/devices/", payload)
        setCreatedToken(created.token)
      }
      refetchDevices()
    } finally {
      setSaving(false)
    }
  }

  async function handleDelete(device: Device) {
    if (!confirm(`Delete screen "${device.name}"?`)) return
    await api.delete(`/devices/${device.id}/`)
    refetchDevices()
  }

  return (
    <div>
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-slate-900">Screens</h1>
          <p className="mt-1 text-sm text-slate-500">Your Raspberry Pi devices.</p>
        </div>
        <Button onClick={openCreate}>Add screen</Button>
      </div>

      <div className="mt-6">
        <Table>
          <Thead>
            <tr>
              <Th>Name</Th>
              <Th>Location</Th>
              <Th>Playlist</Th>
              <Th>Status</Th>
              <Th>Last seen</Th>
              <Th>
                <span className="sr-only">Actions</span>
              </Th>
            </tr>
          </Thead>
          <Tbody>
            {devices?.map((device) => (
              <Tr key={device.id}>
                <Td className="font-medium text-slate-900">{device.name}</Td>
                <Td>{device.location_name ?? "—"}</Td>
                <Td>{device.playlist_name ?? "—"}</Td>
                <Td>
                  <StatusDot online={device.is_online} />
                </Td>
                <Td>{device.last_seen_at ? new Date(device.last_seen_at).toLocaleString() : "Never"}</Td>
                <Td>
                  <div className="flex justify-end gap-3">
                    <button
                      onClick={() => openEdit(device)}
                      className="text-sm font-medium text-accent-600 hover:text-accent-700"
                    >
                      Edit
                    </button>
                    <button
                      onClick={() => handleDelete(device)}
                      className="text-sm font-medium text-red-600 hover:text-red-700"
                    >
                      Delete
                    </button>
                  </div>
                </Td>
              </Tr>
            ))}
            {devices?.length === 0 && (
              <Tr>
                <Td colSpan={6} className="py-8 text-center text-slate-400">
                  No screens yet.
                </Td>
              </Tr>
            )}
          </Tbody>
        </Table>
      </div>

      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title={editing ? "Edit screen" : "Add screen"}>
        {createdToken ? (
          <div>
            <p className="text-sm text-slate-600">
              Screen created. Copy this device token into the Pi's{" "}
              <code className="rounded bg-slate-100 px-1 py-0.5">config.json</code> — it's shown here only once.
            </p>
            <div className="mt-3 rounded-lg bg-slate-50 p-3 font-mono text-xs break-all text-slate-800">
              {createdToken}
            </div>
            <Button className="mt-4 w-full" onClick={() => setModalOpen(false)}>
              Done
            </Button>
          </div>
        ) : (
          <div className="flex flex-col gap-4">
            <Input id="device-name" label="Name" value={name} onChange={(e) => setName(e.target.value)} required />
            <Select
              id="device-location"
              label="Location"
              value={locationId}
              onChange={(e) => setLocationId(e.target.value)}
            >
              <option value="">— No location —</option>
              {locations?.map((loc) => (
                <option key={loc.id} value={loc.id}>
                  {loc.name}
                </option>
              ))}
            </Select>
            <Input
              id="new-location"
              label="Or create a new location"
              placeholder="e.g. Downtown Cafe"
              value={newLocationName}
              onChange={(e) => setNewLocationName(e.target.value)}
            />
            <Select
              id="device-playlist"
              label="Playlist"
              value={playlistId}
              onChange={(e) => setPlaylistId(e.target.value)}
            >
              <option value="">— No playlist —</option>
              {playlists?.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name}
                </option>
              ))}
            </Select>
            <Button onClick={handleSave} disabled={saving || !name}>
              {saving ? "Saving..." : editing ? "Save changes" : "Create screen"}
            </Button>
          </div>
        )}
      </Modal>
    </div>
  )
}

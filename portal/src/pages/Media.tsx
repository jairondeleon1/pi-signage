import { useRef, useState, type ChangeEvent } from "react"
import { api } from "../lib/api"
import { useResource } from "../lib/useResource"
import type { MediaItem } from "../lib/types"
import { Button } from "../components/ui/Button"
import { Card } from "../components/ui/Card"

export function Media() {
  const { data: items, refetch } = useResource<MediaItem[]>("/media-items/")
  const fileInputRef = useRef<HTMLInputElement>(null)
  const [uploading, setUploading] = useState(false)

  async function handleFileChange(e: ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0]
    if (!file) return
    setUploading(true)
    try {
      const form = new FormData()
      form.append("name", file.name)
      form.append("image", file)
      await api.post("/media-items/", form)
      refetch()
    } finally {
      setUploading(false)
      if (fileInputRef.current) fileInputRef.current.value = ""
    }
  }

  async function handleDelete(item: MediaItem) {
    if (!confirm(`Delete "${item.name}"?`)) return
    await api.delete(`/media-items/${item.id}/`)
    refetch()
  }

  return (
    <div>
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-slate-900">Media</h1>
          <p className="mt-1 text-sm text-slate-500">Images available to use in playlists.</p>
        </div>
        <div>
          <input
            ref={fileInputRef}
            type="file"
            accept="image/*"
            onChange={handleFileChange}
            className="hidden"
            id="media-upload"
          />
          <Button onClick={() => fileInputRef.current?.click()} disabled={uploading}>
            {uploading ? "Uploading..." : "Upload image"}
          </Button>
        </div>
      </div>

      <div className="mt-6 grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-4">
        {items?.map((item) => (
          <Card key={item.id} className="overflow-hidden">
            <div className="aspect-video bg-slate-100">
              <img src={item.image} alt={item.name} className="h-full w-full object-cover" />
            </div>
            <div className="flex items-center justify-between p-3">
              <p className="truncate text-sm font-medium text-slate-700">{item.name}</p>
              <button
                onClick={() => handleDelete(item)}
                className="shrink-0 text-xs font-medium text-red-600 hover:text-red-700"
              >
                Delete
              </button>
            </div>
          </Card>
        ))}
        {items?.length === 0 && (
          <p className="col-span-full py-12 text-center text-slate-400">No media uploaded yet.</p>
        )}
      </div>
    </div>
  )
}

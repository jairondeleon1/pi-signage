import { useEffect, useState } from "react"
import { useParams } from "react-router-dom"
import {
  DndContext,
  closestCenter,
  PointerSensor,
  useSensor,
  useSensors,
  type DragEndEvent,
} from "@dnd-kit/core"
import { SortableContext, arrayMove, useSortable, verticalListSortingStrategy } from "@dnd-kit/sortable"
import { CSS } from "@dnd-kit/utilities"
import { api } from "../lib/api"
import { useResource } from "../lib/useResource"
import type { MediaItem, Playlist, PlaylistItem, PlaylistItemType, TemplateBinding } from "../lib/types"
import { Button } from "../components/ui/Button"
import { Card } from "../components/ui/Card"
import { Modal } from "../components/ui/Modal"
import { Select } from "../components/ui/Select"
import { Input } from "../components/ui/Input"
import { Badge } from "../components/ui/Badge"

function SortableItem({ item, onRemove }: { item: PlaylistItem; onRemove: () => void }) {
  const { attributes, listeners, setNodeRef, transform, transition, isDragging } = useSortable({ id: item.id })
  const style = {
    transform: CSS.Transform.toString(transform),
    transition,
    opacity: isDragging ? 0.5 : 1,
  }

  return (
    <div ref={setNodeRef} style={style} {...attributes}>
      <Card className="flex items-center gap-4 p-3">
        <button
          {...listeners}
          className="cursor-grab touch-none px-1 text-lg text-slate-300 hover:text-slate-500"
          aria-label="Drag to reorder"
        >
          ⠿
        </button>
        <div className="h-14 w-24 shrink-0 overflow-hidden rounded-lg bg-slate-100">
          {item.resolved_image_url ? (
            <img src={item.resolved_image_url} alt="" className="h-full w-full object-cover" />
          ) : (
            <div className="flex h-full items-center justify-center text-xs text-slate-400">No preview</div>
          )}
        </div>
        <div className="flex-1">
          <div className="flex items-center gap-2">
            <p className="text-sm font-medium text-slate-800">
              {item.item_type === "static_image" ? item.media_item_name : item.template_binding_name}
            </p>
            <Badge tone={item.item_type === "static_image" ? "gray" : "accent"}>
              {item.item_type === "static_image" ? "Image" : "Menu slide"}
            </Badge>
          </div>
          <p className="mt-0.5 text-xs text-slate-500">{item.duration_seconds}s on screen</p>
        </div>
        <button onClick={onRemove} className="text-xs font-medium text-red-600 hover:text-red-700">
          Remove
        </button>
      </Card>
    </div>
  )
}

export function PlaylistDetail() {
  const { id } = useParams<{ id: string }>()
  const { data: playlist, refetch } = useResource<Playlist>(`/playlists/${id}/`)
  const { data: mediaItems } = useResource<MediaItem[]>("/media-items/")
  const { data: bindings } = useResource<TemplateBinding[]>("/template-bindings/")

  const [items, setItems] = useState<PlaylistItem[]>([])
  const [addModalOpen, setAddModalOpen] = useState(false)
  const [addType, setAddType] = useState<PlaylistItemType>("static_image")
  const [selectedMediaId, setSelectedMediaId] = useState("")
  const [selectedBindingId, setSelectedBindingId] = useState("")
  const [duration, setDuration] = useState(10)

  useEffect(() => {
    if (playlist) setItems(playlist.items)
  }, [playlist])

  const sensors = useSensors(useSensor(PointerSensor, { activationConstraint: { distance: 4 } }))

  async function handleDragEnd(event: DragEndEvent) {
    const { active, over } = event
    if (!over || active.id === over.id) return

    const oldIndex = items.findIndex((i) => i.id === active.id)
    const newIndex = items.findIndex((i) => i.id === over.id)
    const reordered = arrayMove(items, oldIndex, newIndex)
    setItems(reordered)

    await api.post(`/playlists/${id}/reorder/`, { item_ids: reordered.map((i) => i.id) })
    refetch()
  }

  async function handleAddItem() {
    await api.post("/playlist-items/", {
      playlist: Number(id),
      item_type: addType,
      media_item: addType === "static_image" ? Number(selectedMediaId) : null,
      template_binding: addType === "templated_slide" ? Number(selectedBindingId) : null,
      order: items.length,
      duration_seconds: duration,
    })
    setAddModalOpen(false)
    setSelectedMediaId("")
    setSelectedBindingId("")
    setDuration(10)
    refetch()
  }

  async function handleRemove(itemId: number) {
    await api.delete(`/playlist-items/${itemId}/`)
    refetch()
  }

  if (!playlist) return null

  return (
    <div>
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-slate-900">{playlist.name}</h1>
          <p className="mt-1 text-sm text-slate-500">
            Drag to reorder. Version {playlist.version} — this is what devices assigned to this playlist show.
          </p>
        </div>
        <Button onClick={() => setAddModalOpen(true)}>Add item</Button>
      </div>

      <div className="mt-6">
        <DndContext sensors={sensors} collisionDetection={closestCenter} onDragEnd={handleDragEnd}>
          <SortableContext items={items.map((i) => i.id)} strategy={verticalListSortingStrategy}>
            <div className="flex flex-col gap-2">
              {items.map((item) => (
                <SortableItem key={item.id} item={item} onRemove={() => handleRemove(item.id)} />
              ))}
            </div>
          </SortableContext>
        </DndContext>
        {items.length === 0 && (
          <p className="py-12 text-center text-slate-400">No items yet — add an image or menu slide.</p>
        )}
      </div>

      <Modal open={addModalOpen} onClose={() => setAddModalOpen(false)} title="Add playlist item">
        <div className="flex flex-col gap-4">
          <Select
            id="item-type"
            label="Type"
            value={addType}
            onChange={(e) => setAddType(e.target.value as PlaylistItemType)}
          >
            <option value="static_image">Static image</option>
            <option value="templated_slide">Templated menu slide</option>
          </Select>

          {addType === "static_image" ? (
            <Select
              id="media-item"
              label="Image"
              value={selectedMediaId}
              onChange={(e) => setSelectedMediaId(e.target.value)}
            >
              <option value="">— Select an image —</option>
              {mediaItems?.map((m) => (
                <option key={m.id} value={m.id}>
                  {m.name}
                </option>
              ))}
            </Select>
          ) : (
            <Select
              id="template-binding"
              label="Menu binding"
              value={selectedBindingId}
              onChange={(e) => setSelectedBindingId(e.target.value)}
            >
              <option value="">— Select a binding —</option>
              {bindings?.map((b) => (
                <option key={b.id} value={b.id}>
                  {b.name}
                </option>
              ))}
            </Select>
          )}

          <Input
            id="duration"
            label="Duration (seconds)"
            type="number"
            min={1}
            value={duration}
            onChange={(e) => setDuration(Number(e.target.value))}
          />

          <Button
            onClick={handleAddItem}
            disabled={addType === "static_image" ? !selectedMediaId : !selectedBindingId}
          >
            Add to playlist
          </Button>
        </div>
      </Modal>
    </div>
  )
}

import { useEffect, useState } from "react"
import { api } from "../lib/api"
import { useResource } from "../lib/useResource"
import type { DataSourceConnection, RenderStatus, Template, TemplateBinding } from "../lib/types"
import { Button } from "../components/ui/Button"
import { Card } from "../components/ui/Card"
import { Modal } from "../components/ui/Modal"
import { Input } from "../components/ui/Input"
import { Select } from "../components/ui/Select"
import { Badge } from "../components/ui/Badge"

const STATUS_TONE: Record<RenderStatus, "green" | "red" | "amber"> = {
  success: "green",
  failed: "red",
  pending: "amber",
}

export function Bindings() {
  const { data: bindings, refetch } = useResource<TemplateBinding[]>("/template-bindings/")
  const { data: templates } = useResource<Template[]>("/templates/")
  const { data: dataSources } = useResource<DataSourceConnection[]>("/data-sources/")

  const [modalOpen, setModalOpen] = useState(false)
  const [name, setName] = useState("")
  const [templateId, setTemplateId] = useState("")
  const [dataSourceId, setDataSourceId] = useState("")
  const [intervalMinutes, setIntervalMinutes] = useState(15)
  const [fieldMapping, setFieldMapping] = useState<Record<string, string>>({})
  const [saving, setSaving] = useState(false)

  const selectedTemplate = templates?.find((t) => String(t.id) === templateId)

  useEffect(() => {
    if (!selectedTemplate) {
      setFieldMapping({})
      return
    }
    setFieldMapping((prev) => {
      const next: Record<string, string> = {}
      for (const token of selectedTemplate.detected_tokens) {
        next[token] = prev[token] ?? ""
      }
      return next
    })
  }, [selectedTemplate])

  async function handleCreate() {
    setSaving(true)
    try {
      await api.post("/template-bindings/", {
        name,
        template: Number(templateId),
        data_source: Number(dataSourceId),
        field_mapping: fieldMapping,
        render_interval_minutes: intervalMinutes,
      })
      setModalOpen(false)
      setName("")
      setTemplateId("")
      setDataSourceId("")
      refetch()
    } finally {
      setSaving(false)
    }
  }

  async function handleDelete(binding: TemplateBinding) {
    if (!confirm(`Delete "${binding.name}"?`)) return
    await api.delete(`/template-bindings/${binding.id}/`)
    refetch()
  }

  return (
    <div>
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-slate-900">Menu Bindings</h1>
          <p className="mt-1 text-sm text-slate-500">
            Connects a template's placeholders to live data, on a schedule.
          </p>
        </div>
        <Button onClick={() => setModalOpen(true)}>Add binding</Button>
      </div>

      <div className="mt-6 flex flex-col gap-3">
        {bindings?.map((binding) => (
          <Card key={binding.id} className="p-4">
            <div className="flex items-start justify-between">
              <div>
                <p className="font-medium text-slate-900">{binding.name}</p>
                <p className="mt-1 text-sm text-slate-500">
                  {binding.template_name} &middot; {binding.data_source_name} &middot; every{" "}
                  {binding.render_interval_minutes}m
                </p>
                <div className="mt-2">
                  {binding.latest_render ? (
                    <Badge tone={STATUS_TONE[binding.latest_render.status]}>
                      Last render: {binding.latest_render.status} (v{binding.latest_render.version})
                    </Badge>
                  ) : (
                    <Badge tone="gray">Not rendered yet</Badge>
                  )}
                </div>
              </div>
              <button
                onClick={() => handleDelete(binding)}
                className="shrink-0 text-xs font-medium text-red-600 hover:text-red-700"
              >
                Delete
              </button>
            </div>
          </Card>
        ))}
        {bindings?.length === 0 && <p className="py-12 text-center text-slate-400">No menu bindings yet.</p>}
      </div>

      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title="Add menu binding">
        <div className="flex flex-col gap-4">
          <Input id="binding-name" label="Name" value={name} onChange={(e) => setName(e.target.value)} required />
          <Select
            id="binding-template"
            label="Template"
            value={templateId}
            onChange={(e) => setTemplateId(e.target.value)}
          >
            <option value="">— Select a template —</option>
            {templates?.map((t) => (
              <option key={t.id} value={t.id}>
                {t.name}
              </option>
            ))}
          </Select>
          <Select
            id="binding-source"
            label="Data source"
            value={dataSourceId}
            onChange={(e) => setDataSourceId(e.target.value)}
          >
            <option value="">— Select a data source —</option>
            {dataSources?.map((s) => (
              <option key={s.id} value={s.id}>
                {s.name}
              </option>
            ))}
          </Select>
          <Input
            id="binding-interval"
            label="Render every (minutes)"
            type="number"
            min={1}
            value={intervalMinutes}
            onChange={(e) => setIntervalMinutes(Number(e.target.value))}
          />

          {selectedTemplate && selectedTemplate.detected_tokens.length > 0 && (
            <div className="flex flex-col gap-2">
              <p className="text-sm font-medium text-slate-700">Field mapping</p>
              <p className="text-xs text-slate-500">
                Map each placeholder to a dotted path into the data source, e.g.{" "}
                <code className="rounded bg-slate-100 px-1 py-0.5">items.0.name</code>.
              </p>
              {selectedTemplate.detected_tokens.map((token) => (
                <div key={token} className="flex items-center gap-2">
                  <code className="w-40 shrink-0 truncate rounded bg-slate-100 px-2 py-1.5 text-xs">{token}</code>
                  <input
                    value={fieldMapping[token] ?? ""}
                    onChange={(e) => setFieldMapping((prev) => ({ ...prev, [token]: e.target.value }))}
                    placeholder="items.0.name"
                    className="flex-1 rounded-lg border border-slate-300 px-2 py-1.5 text-xs focus:border-accent-500 focus:ring-2 focus:ring-accent-100 focus:outline-none"
                  />
                </div>
              ))}
            </div>
          )}

          <Button onClick={handleCreate} disabled={saving || !name || !templateId || !dataSourceId}>
            {saving ? "Saving..." : "Create binding"}
          </Button>
        </div>
      </Modal>
    </div>
  )
}

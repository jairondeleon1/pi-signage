import { useState } from "react"
import { api } from "../lib/api"
import { useResource } from "../lib/useResource"
import type { DataSourceConnection, ProviderKey } from "../lib/types"
import { Button } from "../components/ui/Button"
import { Card } from "../components/ui/Card"
import { Modal } from "../components/ui/Modal"
import { Input } from "../components/ui/Input"
import { Select } from "../components/ui/Select"
import { Badge } from "../components/ui/Badge"

const DEFAULT_JSON = '[{"name": "Cheeseburger", "price": "9.99", "description": "with fries", "category": "Mains"}]'

export function DataSources() {
  const { data: sources, refetch } = useResource<DataSourceConnection[]>("/data-sources/")
  const [modalOpen, setModalOpen] = useState(false)
  const [name, setName] = useState("")
  const [providerKey, setProviderKey] = useState<ProviderKey>("manual_json")
  const [jsonData, setJsonData] = useState(DEFAULT_JSON)
  const [url, setUrl] = useState("")
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function handleCreate() {
    setSaving(true)
    setError(null)
    try {
      const config = providerKey === "manual_json" ? { json_data: jsonData } : { url }
      await api.post("/data-sources/", { name, provider_key: providerKey, config })
      setModalOpen(false)
      setName("")
      refetch()
    } catch {
      setError("Couldn't save. Check your JSON is valid.")
    } finally {
      setSaving(false)
    }
  }

  async function handleDelete(source: DataSourceConnection) {
    if (!confirm(`Delete "${source.name}"?`)) return
    await api.delete(`/data-sources/${source.id}/`)
    refetch()
  }

  return (
    <div>
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-slate-900">Data Sources</h1>
          <p className="mt-1 text-sm text-slate-500">Where menu data comes from.</p>
        </div>
        <Button onClick={() => setModalOpen(true)}>Add data source</Button>
      </div>

      <div className="mt-6 flex flex-col gap-3">
        {sources?.map((source) => (
          <Card key={source.id} className="flex items-center justify-between p-4">
            <div className="flex items-center gap-2">
              <p className="font-medium text-slate-900">{source.name}</p>
              <Badge tone={source.provider_key === "manual_json" ? "gray" : "accent"}>
                {source.provider_key === "manual_json" ? "Manual JSON" : "Generic REST API"}
              </Badge>
            </div>
            <button
              onClick={() => handleDelete(source)}
              className="text-xs font-medium text-red-600 hover:text-red-700"
            >
              Delete
            </button>
          </Card>
        ))}
        {sources?.length === 0 && <p className="py-12 text-center text-slate-400">No data sources yet.</p>}
      </div>

      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title="Add data source">
        <div className="flex flex-col gap-4">
          <Input id="ds-name" label="Name" value={name} onChange={(e) => setName(e.target.value)} required />
          <Select
            id="ds-provider"
            label="Provider"
            value={providerKey}
            onChange={(e) => setProviderKey(e.target.value as ProviderKey)}
          >
            <option value="manual_json">Manual JSON (for testing)</option>
            <option value="generic_rest_json">Generic REST API</option>
          </Select>

          {providerKey === "manual_json" ? (
            <div className="flex flex-col gap-1.5">
              <label className="text-sm font-medium text-slate-700" htmlFor="ds-json">
                Menu items (JSON)
              </label>
              <textarea
                id="ds-json"
                value={jsonData}
                onChange={(e) => setJsonData(e.target.value)}
                rows={6}
                className="rounded-lg border border-slate-300 px-3 py-2 font-mono text-xs text-slate-900 focus:border-accent-500 focus:ring-2 focus:ring-accent-100 focus:outline-none"
              />
            </div>
          ) : (
            <Input
              id="ds-url"
              label="API URL"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              placeholder="https://..."
            />
          )}

          {error && <p className="text-sm text-red-600">{error}</p>}

          <Button onClick={handleCreate} disabled={saving || !name}>
            {saving ? "Saving..." : "Create data source"}
          </Button>
        </div>
      </Modal>
    </div>
  )
}

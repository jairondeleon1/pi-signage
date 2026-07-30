import { useRef, useState, type ChangeEvent } from "react"
import { api } from "../lib/api"
import { useResource } from "../lib/useResource"
import type { Template } from "../lib/types"
import { Button } from "../components/ui/Button"
import { Card } from "../components/ui/Card"
import { Badge } from "../components/ui/Badge"

export function Templates() {
  const { data: templates, refetch } = useResource<Template[]>("/templates/")
  const fileInputRef = useRef<HTMLInputElement>(null)
  const [uploading, setUploading] = useState(false)

  async function handleFileChange(e: ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0]
    if (!file) return
    setUploading(true)
    try {
      const form = new FormData()
      form.append("name", file.name.replace(/\.pptx$/i, ""))
      form.append("pptx_file", file)
      await api.post("/templates/", form)
      refetch()
    } finally {
      setUploading(false)
      if (fileInputRef.current) fileInputRef.current.value = ""
    }
  }

  async function handleDelete(template: Template) {
    if (!confirm(`Delete "${template.name}"?`)) return
    await api.delete(`/templates/${template.id}/`)
    refetch()
  }

  return (
    <div>
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-slate-900">Templates</h1>
          <p className="mt-1 text-sm text-slate-500">
            Upload a .pptx with <code className="rounded bg-slate-100 px-1 py-0.5">[[TOKEN]]</code> placeholders.
          </p>
        </div>
        <div>
          <input
            ref={fileInputRef}
            type="file"
            accept=".pptx"
            onChange={handleFileChange}
            className="hidden"
            id="template-upload"
          />
          <Button onClick={() => fileInputRef.current?.click()} disabled={uploading}>
            {uploading ? "Uploading..." : "Upload template"}
          </Button>
        </div>
      </div>

      <div className="mt-6 flex flex-col gap-3">
        {templates?.map((template) => (
          <Card key={template.id} className="p-4">
            <div className="flex items-start justify-between">
              <div>
                <p className="font-medium text-slate-900">{template.name}</p>
                <div className="mt-2 flex flex-wrap gap-1.5">
                  {template.detected_tokens.length > 0 ? (
                    template.detected_tokens.map((token) => (
                      <Badge key={token} tone="accent">
                        {token}
                      </Badge>
                    ))
                  ) : (
                    <span className="text-xs text-slate-400">No placeholders detected</span>
                  )}
                </div>
              </div>
              <button
                onClick={() => handleDelete(template)}
                className="shrink-0 text-xs font-medium text-red-600 hover:text-red-700"
              >
                Delete
              </button>
            </div>
          </Card>
        ))}
        {templates?.length === 0 && (
          <p className="py-12 text-center text-slate-400">No templates uploaded yet.</p>
        )}
      </div>
    </div>
  )
}

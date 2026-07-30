export interface Location {
  id: number
  name: string
  address: string
}

export interface Device {
  id: number
  name: string
  location: number | null
  location_name: string | null
  token: string
  playlist: number | null
  playlist_name: string | null
  is_active: boolean
  last_seen_at: string | null
  last_synced_manifest_version: number | null
  app_version: string
  created_at: string
  is_online: boolean
}

export interface MediaItem {
  id: number
  name: string
  image: string
  checksum: string
  uploaded_at: string
}

export type PlaylistItemType = "static_image" | "templated_slide"

export interface PlaylistItem {
  id: number
  playlist: number
  item_type: PlaylistItemType
  media_item: number | null
  media_item_name: string | null
  template_binding: number | null
  template_binding_name: string | null
  order: number
  duration_seconds: number
  resolved_image_url: string | null
}

export interface Playlist {
  id: number
  name: string
  version: number
  created_at: string
  updated_at: string
  items: PlaylistItem[]
}

export type ProviderKey = "manual_json" | "generic_rest_json"

export interface DataSourceConnection {
  id: number
  name: string
  provider_key: ProviderKey
  config: Record<string, unknown>
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface Template {
  id: number
  name: string
  pptx_file: string
  detected_tokens: string[]
  uploaded_at: string
  updated_at: string
}

export type RenderStatus = "pending" | "success" | "failed"

export interface RenderedSlide {
  id: number
  binding: number
  version: number
  image: string | null
  checksum: string
  status: RenderStatus
  error_message: string
  rendered_at: string
}

export interface TemplateBinding {
  id: number
  name: string
  template: number
  template_name: string
  data_source: number
  data_source_name: string
  field_mapping: Record<string, string>
  is_active: boolean
  render_interval_minutes: number
  created_at: string
  updated_at: string
  latest_render: RenderedSlide | null
}

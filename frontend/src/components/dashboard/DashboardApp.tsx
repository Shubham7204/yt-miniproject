import "../../App.css"
import { useEffect, useMemo, useState } from "react"
import { GalleryHorizontal } from "lucide-react"
import { Button } from "@/components/ui/button"
import { useIsMobile } from "@/hooks/use-mobile"
import {
  SidebarInset,
  SidebarProvider,
  SidebarTrigger,
} from "@/components/ui/sidebar"
import { TooltipProvider } from "@/components/ui/tooltip"
import { DashboardSidebar } from "./DashboardSidebar"
import { PreviewPanel } from "./PreviewPanel"
import { ControlDock } from "./ControlDock"
import { GalleryView } from "./GalleryView"
import { defaultForm } from "./controls"
import type { FormState } from "./controls"
import type { View } from "./DashboardSidebar"
import type { Mode } from "./ControlDock"
import type { ThumbnailImage } from "./PreviewPanel"
import type { HistoryItem } from "./GalleryView"

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000"

type ThumbnailResponse = {
  id: string
  mode: string
  prompt_used: string
  images: ThumbnailImage[]
  num_generated: number
  metadata: Record<string, unknown>
}

async function readApiError(response: Response) {
  try {
    const body = await response.json()
    if (typeof body.detail === "string") return body.detail
    if (body.detail?.message) return body.detail.message
    if (body.message) return body.message
  } catch {
    return response.statusText
  }
  return response.statusText
}

interface DashboardAppProps {
  onBackHome: () => void
}

export function DashboardApp({ onBackHome }: DashboardAppProps) {
  const isMobile = useIsMobile()
  const [sidebarOpen, setSidebarOpen] = useState(() => window.innerWidth >= 1024)
  const [view, setView] = useState<View>("dashboard")
  const [mode, setMode] = useState<Mode>("text")
  const [form, setForm] = useState<FormState>(defaultForm)
  const [result, setResult] = useState<ThumbnailResponse | null>(null)
  const [history, setHistory] = useState<HistoryItem[]>([])
  const [activeImage, setActiveImage] = useState(0)
  const [isLoading, setIsLoading] = useState(false)
  const [isHistoryLoading, setIsHistoryLoading] = useState(false)
  const [error, setError] = useState("")

  const lastPrompt = result?.prompt_used ?? history[0]?.prompt ?? ""
  const currentImage = result?.images[activeImage]
  const currentImages = result?.images ?? []

  const canSubmit = useMemo(() => {
    if (isLoading) return false
    if (mode === "youtube") return form.idea.trim().length > 2 && form.youtubeUrl.trim().length > 5
    if (mode === "image") return form.idea.trim().length > 2 && Boolean(form.referenceFile)
    if (mode === "edit") {
      return (lastPrompt.length > 0 || Boolean(form.editRefFile)) && form.editInstruction.trim().length > 2
    }
    return form.idea.trim().length > 2 && form.topic.trim().length > 1
  }, [form, isLoading, lastPrompt.length, mode])

  useEffect(() => {
    void loadHistory()
  }, [])

  async function loadHistory() {
    setIsHistoryLoading(true)
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/history?limit=24`)
      if (!response.ok) throw new Error(await readApiError(response))
      const data = (await response.json()) as { items: HistoryItem[] }
      setHistory(data.items ?? [])
    } catch (err) {
      console.warn(err)
    } finally {
      setIsHistoryLoading(false)
    }
  }

  function updateForm<K extends keyof FormState>(key: K, value: FormState[K]) {
    setForm((current) => ({ ...current, [key]: value }))
  }

  async function submit() {
    if (!canSubmit) return
    setIsLoading(true)
    setError("")
    try {
      const num_images = Number(form.numImages)
      let response: Response

      if (mode === "youtube") {
        if (form.faceFile) {
          const data = new FormData()
          data.append("youtube_url", form.youtubeUrl)
          data.append("idea", form.idea)
          data.append("niche", form.niche)
          data.append("tone", form.tone)
          data.append("num_images", String(num_images))
          data.append("face_file", form.faceFile)
          response = await fetch(`${API_BASE_URL}/api/v1/inspiration/youtube`, { method: "POST", body: data })
        } else {
          response = await fetch(`${API_BASE_URL}/api/v1/inspiration/youtube`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ youtube_url: form.youtubeUrl, idea: form.idea, niche: form.niche, tone: form.tone, num_images }),
          })
        }
      } else if (mode === "image") {
        const data = new FormData()
        data.append("idea", form.idea)
        data.append("num_images", String(num_images))
        if (form.referenceFile) data.append("file", form.referenceFile)
        if (form.faceFile) data.append("face_file", form.faceFile)
        response = await fetch(`${API_BASE_URL}/api/v1/inspiration/image`, { method: "POST", body: data })
      } else if (mode === "edit") {
        // Use FormData when image files are attached, plain JSON otherwise
        if (form.editFaceFile || form.editRefFile) {
          const data = new FormData()
          data.append("previous_prompt", lastPrompt || "Use the attached reference thumbnail as the original design.")
          data.append("edit_instruction", form.editInstruction)
          data.append("num_images", String(num_images))
          if (form.editFaceFile) data.append("face_file", form.editFaceFile)
          if (form.editRefFile) data.append("ref_file", form.editRefFile)
          response = await fetch(`${API_BASE_URL}/api/v1/edit`, { method: "POST", body: data })
        } else {
          response = await fetch(`${API_BASE_URL}/api/v1/edit`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ previous_prompt: lastPrompt, edit_instruction: form.editInstruction, num_images }),
          })
        }

      } else {
        if (form.faceFile) {
          const data = new FormData()
          data.append("idea", form.idea)
          data.append("topic", form.topic)
          data.append("niche", form.niche)
          data.append("tone", form.tone)
          data.append("audience", form.audience)
          data.append("include_face", String(form.includeFace))
          data.append("include_text", String(form.includeText))
          if (form.includeText) data.append("thumbnail_text", form.thumbnailText)
          data.append("num_images", String(num_images))
          data.append("face_file", form.faceFile)
          response = await fetch(`${API_BASE_URL}/api/v1/generate`, { method: "POST", body: data })
        } else {
          response = await fetch(`${API_BASE_URL}/api/v1/generate`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              idea: form.idea, topic: form.topic, niche: form.niche, tone: form.tone,
              audience: form.audience, include_face: form.includeFace, include_text: form.includeText,
              thumbnail_text: form.includeText ? form.thumbnailText : undefined, num_images,
            }),
          })
        }
      }

      if (!response.ok) throw new Error(await readApiError(response))
      const data = (await response.json()) as ThumbnailResponse
      setResult(data)
      setActiveImage(0)
      setView("dashboard")
      await loadHistory()
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong.")
    } finally {
      setIsLoading(false)
    }
  }

  async function regenerate() {
    if (!lastPrompt || isLoading) return
    setIsLoading(true)
    setError("")
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/regenerate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ previous_prompt: lastPrompt, variation_strength: form.variationStrength, num_images: Number(form.numImages) }),
      })
      if (!response.ok) throw new Error(await readApiError(response))
      const data = (await response.json()) as ThumbnailResponse
      setResult(data)
      setActiveImage(0)
      await loadHistory()
    } catch (err) {
      setError(err instanceof Error ? err.message : "Regenerate failed.")
    } finally {
      setIsLoading(false)
    }
  }

  function useHistoryItem(item: HistoryItem) {
    setResult({
      id: item._id,
      mode: item.mode,
      prompt_used: item.prompt,
      images: item.images.map((filename, index) => ({ index, filename, url: `/thumbnails/${filename}` })),
      num_generated: item.images.length,
      metadata: item.metadata ?? {},
    })
    setActiveImage(0)
    setView("dashboard")
  }

  return (
    <TooltipProvider>
      <SidebarProvider open={sidebarOpen} onOpenChange={setSidebarOpen}>
        <DashboardSidebar
          view={view}
          setView={setView}
          onBackHome={onBackHome}
          historyCount={history.length}
          isHistoryLoading={isHistoryLoading}
        />
        <SidebarInset className="app-shell">
          <header className="topbar">
            {(isMobile || !sidebarOpen) ? (
              <SidebarTrigger className="surface-button sidebar-toggle" />
            ) : null}
            <div className="ml-auto flex items-center gap-2">
              <Button className="surface-button" variant="outline" onClick={() => setView("gallery")}>
                <GalleryHorizontal />
                Gallery
              </Button>
            </div>
          </header>

          <main className="workspace">
            {view === "gallery" ? (
              <GalleryView
                history={history}
                isLoading={isHistoryLoading}
                onRefresh={loadHistory}
                onSelect={useHistoryItem}
              />
            ) : (
              <>
                <PreviewPanel
                  isLoading={isLoading}
                  currentImage={currentImage}
                  currentImages={currentImages}
                  activeImage={activeImage}
                  setActiveImage={setActiveImage}
                />
                <ControlDock
                  mode={mode}
                  setMode={setMode}
                  form={form}
                  updateForm={updateForm}
                  canSubmit={canSubmit}
                  isLoading={isLoading}
                  lastPrompt={lastPrompt}
                  error={error}
                  onSubmit={submit}
                  onRegenerate={regenerate}
                />
              </>
            )}
          </main>
        </SidebarInset>
      </SidebarProvider>
    </TooltipProvider>
  )
}

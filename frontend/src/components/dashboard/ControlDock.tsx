import { Loader2, PencilLine, ImageIcon, PlaySquare, RefreshCw, Text, Wand2 } from "lucide-react"
import { Button } from "@/components/ui/button"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { cn } from "@/lib/utils"
import {
  TextControls,
  YoutubeControls,
  ImageControls,
  EditControls,
  titleCase,
} from "./controls"
import type { FormState } from "./controls"

const strengths = ["subtle", "medium", "strong"]

export type Mode = "text" | "youtube" | "image" | "edit"

interface ControlDockProps {
  mode: Mode
  setMode: (m: Mode) => void
  form: FormState
  updateForm: <K extends keyof FormState>(key: K, value: FormState[K]) => void
  canSubmit: boolean
  isLoading: boolean
  lastPrompt: string
  error: string
  onSubmit: () => void
  onRegenerate: () => void
}

export function ControlDock({
  mode,
  setMode,
  form,
  updateForm,
  canSubmit,
  isLoading,
  lastPrompt,
  error,
  onSubmit,
  onRegenerate,
}: ControlDockProps) {
  return (
    <section className="control-dock">
      <Tabs value={mode} onValueChange={(value) => setMode(value as Mode)}>
        <TabsList className="dock-tabs">
          <TabsTrigger value="text">
            <Text />
            Text To Thumbnail
          </TabsTrigger>
          <TabsTrigger value="youtube">
            <PlaySquare />
            YouTube
          </TabsTrigger>
          <TabsTrigger value="image">
            <ImageIcon />
            Inspiration
          </TabsTrigger>
          <TabsTrigger value="edit">
            <PencilLine />
            Edit
          </TabsTrigger>
        </TabsList>

        <div className="control-panel">
          <TabsContent value="text">
            <TextControls form={form} updateForm={updateForm} />
          </TabsContent>
          <TabsContent value="youtube">
            <YoutubeControls form={form} updateForm={updateForm} />
          </TabsContent>
          <TabsContent value="image">
            <ImageControls form={form} updateForm={updateForm} />
          </TabsContent>
          <TabsContent value="edit">
            <EditControls hasPrompt={Boolean(lastPrompt)} form={form} updateForm={updateForm} />
          </TabsContent>

          {error && <p className="error-text">{error}</p>}

          <div className="actions">
            <div className="compact-row">
              <Select
                value={form.numImages}
                onValueChange={(value) => updateForm("numImages", value)}
              >
                <SelectTrigger className="w-[92px] bg-white">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {["1", "2", "3", "4"].map((value) => (
                    <SelectItem key={value} value={value}>
                      {value} image{value === "1" ? "" : "s"}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
              <Select
                value={form.variationStrength}
                onValueChange={(value) => updateForm("variationStrength", value)}
              >
                <SelectTrigger className="w-[118px] bg-white">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {strengths.map((strength) => (
                    <SelectItem key={strength} value={strength}>
                      {titleCase(strength)}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
            <div className="compact-row">
              <Button disabled={!lastPrompt || isLoading} variant="outline" onClick={onRegenerate}>
                <RefreshCw className={cn(isLoading && "animate-spin")} />
                Regenerate
              </Button>
              <Button disabled={!canSubmit} onClick={onSubmit}>
                {isLoading ? <Loader2 className="animate-spin" /> : <Wand2 />}
                Create
              </Button>
            </div>
          </div>
        </div>
      </Tabs>
    </section>
  )
}

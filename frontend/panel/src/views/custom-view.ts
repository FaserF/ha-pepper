import { html, type TemplateResult } from "lit";
import {
  type AsyncViewState,
  type AutoOverviewState,
  type HaRepoMeta,
  type OverviewHassApi,
  type StandardPanelDiagnosticItem,
  type StandardPanelHealthItem,
  type StandardPanelKpi,
  fmtNumber,
  fmtRelative,
  fmtValue,
  renderAsyncView,
  renderStandardPanel,
} from "@faserf/ha-ui";

export type StandardSection = "status" | "health" | "config" | "diagnostics" | "about";

export interface CustomViewOptions {
  activeSection: StandardSection;
  onSectionChange: (section: StandardSection) => void;
  onRefresh?: () => void;
}

function buildState(overview?: AutoOverviewState): AsyncViewState<AutoOverviewState> {
  if (overview?.loading && !overview.entities.length) return { status: "loading" };
  if (overview?.error) return { status: "error", error: overview.error, message: overview.error };
  const data: AutoOverviewState = overview ?? {
    entities: [],
    devices: {},
    query: "",
    platformFilter: "all",
    expandedEntityIds: {},
  };
  return { status: "data", data };
}

/**
 * Pepper Deal Platform standard panel built on @faserf/ha-ui v10 renderStandardPanel.
 */
export function renderCustomView(
  meta: HaRepoMeta,
  hass?: OverviewHassApi,
  overview?: AutoOverviewState,
  opts?: CustomViewOptions,
): TemplateResult {
  const rendered = renderAsyncView(buildState(overview), {
    onRetry: opts?.onRefresh,
    renderData: (data) => {
      const states = hass?.states ?? {};
      const entities = data.entities ?? [];
      const available = entities.filter((e) => {
        const s = states[e.entity_id]?.state;
        return s !== undefined && s !== "unknown" && s !== "unavailable";
      });
      const dealSensors = entities.filter((e) => e.entity_id.includes("deal") || e.entity_id.includes("hot"));
      const kpis: StandardPanelKpi[] = [
        { id: "entities", label: "Entities", value: fmtNumber(entities.length), sub: `${fmtNumber(available.length)} reporting` },
        { id: "deals", label: "Deal Sensors", value: fmtNumber(dealSensors.length), sub: "Active feed monitors" },
        { id: "devices", label: "Instances", value: fmtNumber(Object.keys(data.devices ?? {}).length), sub: meta.domain },
        { id: "version", label: "Version", value: `v${meta.version}`, sub: "HA panel v10" },
      ];
      const health: StandardPanelHealthItem[] = entities.slice(0, 12).map((e) => {
        const st = states[e.entity_id] as { state?: string; last_updated?: string } | undefined;
        const raw = st?.state;
        const ok = raw !== undefined && raw !== "unknown" && raw !== "unavailable";
        return {
          id: e.entity_id,
          label: e.name || e.original_name || e.entity_id,
          status: ok ? "ok" : "warn",
          detail: `${e.entity_id}: ${fmtValue(raw)}`,
          updatedAt: st?.last_updated ? fmtRelative(st.last_updated) : undefined,
        };
      });
      const diagnostics: StandardPanelDiagnosticItem[] = [
        { label: "Domain", value: meta.domain },
        { label: "Panel Version", value: meta.version },
        { label: "Total Entities", value: fmtNumber(entities.length) },
        { label: "Available Entities", value: fmtNumber(available.length) },
        { label: "Devices", value: fmtNumber(Object.keys(data.devices ?? {}).length) },
      ];
      return renderStandardPanel({
        title: meta.name,
        subtitle: "Deal tracker & alert workspace",
        version: meta.version,
        githubRepo: meta.githubRepo,
        activeSection: opts?.activeSection ?? "status",
        onSectionChange: opts?.onSectionChange,
        onRefresh: opts?.onRefresh,
        kpis,
        health,
        diagnostics,
        emptyMessage: "No Pepper entities reported yet.",
      });
    },
  });
  return html`${rendered}`;
}

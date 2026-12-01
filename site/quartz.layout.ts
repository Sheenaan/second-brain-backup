import { PageLayout, SharedLayout } from "./quartz/cfg"
import * as Component from "./quartz/components"
import StatusBox from "./quartz/components/StatusBox"

// components shared across all pages
export const sharedPageComponents: SharedLayout = {
  head: Component.Head(),
  header: [],
  afterBody: [],
  footer: Component.Footer({
    links: {},
  }),
}

// Explorer: readable names for folders whose lowercase path is an abbreviation (owner's request,
// 01.12.2026). Display only; paths stay unchanged. The function is serialised to the browser, so it
// must stay self-contained (no references to outside variables).
// Dated notes (file names starting YYYY-MM-DD: races, weekly recaps, food-log days) and year folders (races/2026)
// are listed newest first
// (owner's request, 01.12.2026); everything else stays alphabetical, folders first.
const explorerOptions = {
  sortFn: (a: any, b: any) => {
    if (a.isFolder !== b.isFolder) return a.isFolder ? -1 : 1
    const dated = /^\d{4}-\d{2}-\d{2}/
    const sa = a.slugSegment ?? ""
    const sb = b.slugSegment ?? ""
    const year = /^\d{4}$/
    if (a.isFolder && year.test(sa) && year.test(sb)) return sb.localeCompare(sa)
    if (!a.isFolder && dated.test(sa) && dated.test(sb)) return sb.localeCompare(sa)
    return a.displayName.localeCompare(b.displayName, undefined, { numeric: true, sensitivity: "base" })
  },
  mapFn: (node: any) => {
    const names: Record<string, string> = { bg3: "BG3", dnd: "D&D", "dnd-vault": "D&D vault" }
    if (node.isFolder && names[node.slugSegment]) {
      node.displayName = names[node.slugSegment]
    }
  },
}

// components for pages that display a single page (e.g. a single note)
export const defaultContentPageLayout: PageLayout = {
  beforeBody: [
    Component.ConditionalRender({
      component: Component.Breadcrumbs(),
      condition: (page) => page.fileData.slug !== "index",
    }),
    Component.ArticleTitle(),
    // Status line: open to-dos, decisions and open questions, counted at build time, linked to their sections.
    StatusBox(),
    Component.ContentMeta(),
    Component.TagList(),
  ],
  left: [
    Component.PageTitle(),
    Component.MobileOnly(Component.Spacer()),
    Component.Flex({
      components: [
        {
          Component: Component.Search(),
          grow: true,
        },
        { Component: Component.Darkmode() },
        { Component: Component.ReaderMode() },
      ],
    }),
    Component.Explorer(explorerOptions),
  ],
  right: [
    Component.Graph(),
    Component.DesktopOnly(Component.TableOfContents()),
    Component.Backlinks(),
  ],
}

// components for pages that display lists of pages  (e.g. tags or folders)
export const defaultListPageLayout: PageLayout = {
  beforeBody: [Component.Breadcrumbs(), Component.ArticleTitle(), Component.ContentMeta()],
  left: [
    Component.PageTitle(),
    Component.MobileOnly(Component.Spacer()),
    Component.Flex({
      components: [
        {
          Component: Component.Search(),
          grow: true,
        },
        { Component: Component.Darkmode() },
      ],
    }),
    Component.Explorer(explorerOptions),
  ],
  right: [],
}

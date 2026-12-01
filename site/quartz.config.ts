import { QuartzConfig } from "./quartz/cfg"
import * as Plugin from "./quartz/plugins"
import { StatusCounter } from "./quartz/plugins/transformers/statusCounter"
import { TitleFromHeading } from "./quartz/plugins/transformers/titleFromHeading"

/**
 * Quartz 4 configuration for the private second-brain site.
 * Copied into the Quartz checkout by site/build.sh. Based on Quartz 4.5.2 defaults.
 *
 * See https://quartz.jzhao.xyz/configuration for more information.
 */
const config: QuartzConfig = {
  configuration: {
    pageTitle: "Second brain",
    pageTitleSuffix: "",
    enableSPA: true,
    enablePopovers: true,
    analytics: null,
    locale: "en-GB",
    baseUrl: process.env.SITE_BASE_URL ?? "second-brain.tt-testa.workers.dev",
    ignorePatterns: ["private", "templates", ".obsidian", "raw"],
    defaultDateType: "modified",
    theme: {
      fontOrigin: "googleFonts",
      cdnCaching: true,
      typography: {
        // Lato for headings and body (owner's request, 01.12.2026). Lato has no 600 weight, so the
        // weights are set explicitly; Quartz's default request (400 and 600) would fail for Lato.
        header: { name: "Lato", weights: [400, 700] },
        body: { name: "Lato", weights: [400, 700], includeItalic: true },
        code: "IBM Plex Mono",
      },
      colors: {
        lightMode: {
          light: "#faf8f8",
          lightgray: "#e5e5e5",
          gray: "#b8b8b8",
          darkgray: "#4e4e4e",
          dark: "#2b2b2b",
          secondary: "#284b63",
          tertiary: "#84a59d",
          highlight: "rgba(143, 159, 169, 0.15)",
          textHighlight: "#fff23688",
        },
        darkMode: {
          light: "#161618",
          lightgray: "#393639",
          gray: "#646464",
          darkgray: "#d4d4d4",
          dark: "#ebebec",
          secondary: "#7b97aa",
          tertiary: "#84a59d",
          highlight: "rgba(143, 159, 169, 0.15)",
          textHighlight: "#b3aa0288",
        },
      },
    },
  },
  plugins: {
    transformers: [
      Plugin.FrontMatter(),
      // First "# Heading" becomes the page title (no duplicate title on the page).
      TitleFromHeading(),
      Plugin.CreatedModifiedDate({
        priority: ["frontmatter", "filesystem"],
      }),
      Plugin.SyntaxHighlighting({
        theme: {
          light: "github-light",
          dark: "github-dark",
        },
        keepBackground: false,
      }),
      Plugin.ObsidianFlavoredMarkdown({ enableInHtmlEmbed: false }),
      Plugin.GitHubFlavoredMarkdown(),
      Plugin.TableOfContents(),
      Plugin.CrawlLinks({ markdownLinkResolution: "shortest" }),
      Plugin.Description(),
      Plugin.Latex({ renderEngine: "katex" }),
      // Must run after GitHubFlavoredMarkdown (heading ids) and ObsidianFlavoredMarkdown (checkboxes).
      StatusCounter(),
    ],
    filters: [Plugin.RemoveDrafts()],
    emitters: [
      Plugin.AliasRedirects(),
      Plugin.ComponentResources(),
      Plugin.ContentPage(),
      // Folder pages: dated notes (file names starting YYYY-MM-DD) newest first, then the rest by title
      // (owner's request, 01.12.2026). Quartz's default sorts by modified date, which ties for notes updated together.
      Plugin.FolderPage({
        sort: (f1: any, f2: any) => {
          const name = (f: any) => String(f.slug ?? "").replace(/\/index$/, "").split("/").pop() ?? ""
          const dated = /^\d{4}(-\d{2}-\d{2})?$|^\d{4}-\d{2}-\d{2}/
          const n1 = name(f1)
          const n2 = name(f2)
          const d1 = dated.test(n1)
          const d2 = dated.test(n2)
          if (d1 && d2) return n2.localeCompare(n1)
          if (d1 !== d2) return d1 ? -1 : 1
          const t1 = String(f1.frontmatter?.title ?? n1).toLowerCase()
          const t2 = String(f2.frontmatter?.title ?? n2).toLowerCase()
          return t1.localeCompare(t2)
        },
      }),
      Plugin.TagPage(),
      Plugin.ContentIndex({
        enableSiteMap: true,
        enableRSS: false,
      }),
      Plugin.Assets(),
      Plugin.Static(),
      Plugin.Favicon(),
      Plugin.NotFoundPage(),

      // CustomOgImages disabled: slower builds, no use on a private site
    ],
  },
}

export default config

import { QuartzTransformerPlugin } from "../types"
import { Root } from "mdast"
import { toString } from "mdast-util-to-string"

/**
 * TitleFromHeading: vault notes carry their title as the first "# Heading" and have no `title:` in the
 * frontmatter, so Quartz showed the file name as the page title and the heading again below it.
 * This plugin makes the first level-1 heading the page title and removes it from the body, so the page
 * shows one title and the status line sits directly under it. A `title:` set in the frontmatter wins.
 * Must run directly after Plugin.FrontMatter(). Copied into quartz/plugins/transformers/ by site/build.sh.
 */
export const TitleFromHeading: QuartzTransformerPlugin = () => ({
  name: "TitleFromHeading",
  markdownPlugins() {
    return [
      () => (tree: Root, file) => {
        const first = tree.children.find((n) => n.type !== "yaml" && n.type !== "html")
        if (!first || first.type !== "heading" || first.depth !== 1) return
        const heading = toString(first).trim()
        const fm = file.data.frontmatter
        if (!heading || !fm) return
        const titleFromFileName = fm.title === file.stem
        if (!titleFromFileName && fm.title !== heading) return
        fm.title = heading
        tree.children.splice(tree.children.indexOf(first), 1)
      },
    ]
  },
})

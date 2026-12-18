"""HTML clean-up before mkdocs-llmstxt turns each page into Markdown.

Runs in place of the plugin's own autoclean (disabled in mkdocs.yml), which
deletes content tab labels.
"""

from __future__ import annotations

from bs4 import BeautifulSoup, Tag
from mkdocs_llmstxt import autoclean


def _heading(soup: BeautifulSoup, text: str) -> Tag:
    paragraph = soup.new_tag("p")
    strong = soup.new_tag("strong")
    strong.string = text.strip()
    paragraph.append(strong)
    return paragraph


def preprocess(soup: BeautifulSoup, output: str) -> None:
    for tabs in soup.select("div.tabbed-set"):
        labels = [label.get_text() for label in tabs.select(":scope > .tabbed-labels label")]
        blocks = tabs.select(":scope > .tabbed-content > .tabbed-block")
        for label, block in zip(labels, blocks):
            block.insert(0, _heading(soup, label))
        for element in tabs.select(":scope > input, :scope > .tabbed-labels"):
            element.decompose()

    for title in soup.select("div.admonition > p.admonition-title, details > summary"):
        title.replace_with(_heading(soup, title.get_text()))
    for box in soup.select("div.admonition, details"):
        box.unwrap()

    autoclean(soup)

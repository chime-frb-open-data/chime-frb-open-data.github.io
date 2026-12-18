// Mark links that leave this site, so extra.css can give them an
// external-link icon. Instant navigation rewrites internal links to
// absolute URLs, so compare hosts rather than looking for "http".
document$.subscribe(() => {
  for (const link of document.querySelectorAll("a[href]")) {
    const external = /^https?:$/.test(link.protocol) && link.host !== location.host
    link.classList.toggle("cfod-external", external)
  }
})

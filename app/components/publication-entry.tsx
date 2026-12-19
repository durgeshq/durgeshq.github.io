import type { Publication } from "../content";

export function PublicationEntry({
  paper,
  headingLevel = 2,
}: {
  paper: Publication;
  headingLevel?: 2 | 3;
}) {
  const Heading = headingLevel === 2 ? "h2" : "h3";
  return (
    <article className="publication-entry">
      <p className="publication-meta">
        {paper.venue ?? "Manuscript"}
        {paper.statusLabel && ` (${paper.statusLabel})`}
      </p>
      <Heading>{paper.url ? <a href={paper.url}>{paper.title}</a> : paper.title}</Heading>
      <p className="publication-authors"><span className="author-names">{paper.authors}</span></p>
      <p className="publication-summary">{paper.status}</p>
      {(paper.url || paper.venueUrl) && (
        <p className="resource-links">
          {paper.url && <a href={paper.url}>{paper.resourceLabel ?? "Paper"}</a>}
          {paper.venueUrl && <a href={paper.venueUrl}>Conference listing</a>}
        </p>
      )}
    </article>
  );
}

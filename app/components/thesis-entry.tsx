import { thesis } from "../content";

export function ThesisEntry({ headingLevel = 2 }: { headingLevel?: 2 | 3 }) {
  const Heading = headingLevel === 2 ? "h2" : "h3";
  return (
    <article className="publication-entry">
      <p className="publication-meta">{thesis.degree} · {thesis.year}</p>
      <Heading id="thesis-heading"><a href={thesis.url}>{thesis.title}</a></Heading>
      <p className="publication-authors"><span className="author-names">{thesis.author}</span></p>
      <p className="publication-summary">
        {thesis.institution}. Supervised by <a href={thesis.supervisorUrl}>{thesis.supervisor}</a>.
      </p>
      <p className="thesis-nomination"><em>{thesis.nomination}</em></p>
      <p className="resource-links"><a href={thesis.url}>Thesis PDF</a></p>
    </article>
  );
}

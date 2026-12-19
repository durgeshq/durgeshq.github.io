import { publications } from "../content";
import { PublicationEntry } from "../components/publication-entry";
import { ThesisEntry } from "../components/thesis-entry";
import { sectionMetadata } from "../site-metadata";

export const metadata = sectionMetadata(
  "Publications",
  "Papers, manuscripts, and Durgesh Kumar's master's thesis in category theory.",
);

export default function PublicationsPage() {
  return (
    <article>
      <header className="page-heading"><h1>Publications</h1></header>
      <div className="publication-list">
        {publications.map((paper) => (
          <PublicationEntry key={paper.id} paper={paper} />
        ))}
        <ThesisEntry />
      </div>
    </article>
  );
}

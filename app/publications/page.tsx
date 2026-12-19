import { publications, workInProgress } from "../content";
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
      <section className="content-section" aria-labelledby="work-in-progress-heading">
        <h2 id="work-in-progress-heading">Work in progress</h2>
        <p>{workInProgress.map((part) => part.text).join("")}</p>
      </section>
    </article>
  );
}

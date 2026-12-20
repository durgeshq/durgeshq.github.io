import { mathAi, upcomingProgrammes } from "../content";
import { SelectedBlogPosts } from "../components/blog-posts";
import { sectionMetadata } from "../site-metadata";

export const metadata = sectionMetadata(
  "Math–AI",
  "Durgesh Kumar on AI safety, human agency, and mathematical research in contextuality and the inverse Galois problem.",
);

function InlineText({ parts }: { parts: { text: string; href?: string }[] }) {
  return parts.map((part) =>
    part.href ? <a key={part.href} href={part.href}>{part.text}</a> : part.text,
  );
}

export default function MathAiPage() {
  const attendance = mathAi.attendance.map((part) => {
    if (part.text !== undefined) return part;
    const programme = upcomingProgrammes.find((item) => item.id === part.programme);
    if (!programme) throw new Error(`Unknown programme: ${part.programme}`);
    return { text: programme.title, href: programme.url };
  });

  return (
    <article className="math-ai-page">
      <header className="page-heading">
        <h1>Math–AI</h1>
      </header>
      <p>
        {mathAi.introduction} <InlineText parts={attendance} />{" "}
        <InlineText parts={mathAi.blog} />
      </p>
      <p>{mathAi.perspective}</p>
      <p id="dirac-labs"><InlineText parts={mathAi.consultancyProjects} /></p>
      <p><InlineText parts={mathAi.projects} /></p>
      <SelectedBlogPosts />
    </article>
  );
}

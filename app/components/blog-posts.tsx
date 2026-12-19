import { blogArchiveUrl, mathAiFeaturedPost, mathAiAdditionalPosts } from "../content";

type BlogPost = typeof mathAiFeaturedPost & { shortTitle?: string };
const posts: BlogPost[] = [mathAiFeaturedPost, ...mathAiAdditionalPosts];

function BlogArchiveLink() {
  return (
    <p className="supporting-text">
      <a href={blogArchiveUrl}>More posts on Substack</a>
    </p>
  );
}

export function SelectedBlogPosts() {
  return (
    <section className="home-section" aria-labelledby="blog-heading">
      <div className="section-heading">
        <h2 id="blog-heading">Selected blog posts</h2>
      </div>
      <ul className="highlight-list">
        {posts.map((post) => (
          <li key={post.url}>
            <a href={post.url}>{post.shortTitle ?? post.title}</a>
            <span className="supporting-text"> · {post.topic}</span>
          </li>
        ))}
      </ul>
      <BlogArchiveLink />
    </section>
  );
}

export function BlogPosts({ idPrefix, titleClassName }: { idPrefix: string; titleClassName?: string }) {
  return (
    <>
      {posts.map((post, index) => (
        <section className="math-ai-entry math-ai-blog" key={post.url} aria-labelledby={`${idPrefix}-${index}`}>
          <header className="math-ai-blog-heading">
            <h2 id={`${idPrefix}-${index}`} className={titleClassName}><a href={post.url}>{post.title}</a></h2>
            {post.subtitle && <p className="page-description">{post.subtitle}</p>}
          </header>
          <p>{post.description}</p>
        </section>
      ))}
      <BlogArchiveLink />
    </>
  );
}

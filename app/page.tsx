import { SectionCards, StartButton } from '@/components/Home';

const HERO_ICONS = ['table', 'code', 'shield', 'branch', 'vector', 'chat'];

export default function HomePage() {
  return (
    <div className="page home">
      <div className="hero">
        <div>
          <p className="eyebrow">Exam DP-800 · SQL AI Developer Associate</p>
          <h1>Build AI-enabled database solutions, one lesson at a time</h1>
          <p className="lede">
            Notes for Microsoft exam DP-800, Developing AI-Enabled Database Solutions. The sections follow the official
            skills outline: database objects and T-SQL, security, performance and deployment, then vectors, search and
            RAG. Every lesson shows the idea in a diagram, gives the T-SQL, and ends with what to remember.
          </p>
          <StartButton />
        </div>
        <div className="hero-icons" aria-hidden="true">
          {HERO_ICONS.map((n) => (
            <img key={n} src={`/icons/${n}.svg`} alt="" width={44} height={44} />
          ))}
        </div>
      </div>

      <h2>The path</h2>
      <SectionCards />

      <h2>How each lesson works</h2>
      <ol className="timeline">
        <li>
          <b>Start from the problem.</b>
          <span>A concrete need: what the application asks for, and why a plain query or a plain table is not enough.</span>
        </li>
        <li>
          <b>Follow the diagram.</b>
          <span>Pictures and animated walk-throughs show each step, in order: what calls what, and what comes back.</span>
        </li>
        <li>
          <b>Read the T-SQL.</b>
          <span>The statement that does the job, the options that the exam asks about, and the traps.</span>
        </li>
        <li>
          <b>Check yourself.</b>
          <span>A short quiz and the key takeaways, then mark the lesson complete and move on.</span>
        </li>
      </ol>

      <footer className="site-foot">
        <span>Built with</span>
        <a href="https://nextjs.org" target="_blank" rel="noreferrer">
          <img src="/logos/nextdotjs.svg" alt="" /> Next.js
        </a>
        <a href="https://vercel.com" target="_blank" rel="noreferrer">
          <img src="/logos/vercel.svg" alt="" /> Vercel
        </a>
      </footer>
    </div>
  );
}

/**
 * Independent-work topics from the teacher's syllabus: inside a module the ones
 * it covers, under a cluster's modules the ones that have no module yet.
 */
export default function IndependentTopics({ topics, note, c }) {
  if (!topics.length) return null;
  const groups = new Map(); // "subject · semester" -> topics, in syllabus order
  topics.forEach((topic) => {
    const name = `${topic.subject} · ${c.semesterName.replace('{n}', topic.semester)}`;
    groups.set(name, [...(groups.get(name) || []), topic]);
  });
  return <section className="dev-panel dev-independent" aria-labelledby="development-independent-heading">
    <h3 id="development-independent-heading">{c.independentTitle}</h3><p className="dev-note">{note}</p>
    {[...groups].map(([name, rows]) => <details key={name} open={groups.size === 1 || undefined}>
      <summary>{name}<span>{rows.length} {c.topics}</span></summary>
      <ol>{rows.map((topic) => <li key={topic.id}><span lang={topic.content_language}>{topic.title}</span>
        <small>{topic.hours} {c.hoursShort}</small></li>)}</ol>
    </details>)}
  </section>;
}

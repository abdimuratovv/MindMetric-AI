import { useCallback, useEffect, useState } from 'react';

import { getCurriculum, openCurriculumFile, uploadCurriculumFile } from '../../api/curriculum.js';
import LanguageSwitcher from '../../components/LanguageSwitcher.jsx';
import { useLanguage } from '../../i18n/LanguageContext.jsx';
import { curriculumCopy } from './copy.js';
import './curriculum.css';

const allLectures = (subject) => subject.semesters.flatMap((semester) => semester.lectures);
const readyCount = (lectures) => lectures.filter((lecture) => lecture.file.size).length;
const fileKeys = (subjects) => new Set(subjects.flatMap((subject) => [
  ...subject.documents.map((document) => document.key),
  ...allLectures(subject).map((lecture) => lecture.file.key),
]));

/**
 * The university's approved syllabi: official documents,
 * lecture topics with their PDFs, and the platform modules that really teach
 * the same topic. Every signed-in role reads it; admins also upload the PDFs.
 */
export default function CurriculumPage({ user, goTo }) {
  const { language } = useLanguage();
  const c = curriculumCopy[language];
  const isAdmin = user.role === 'admin';
  const [subjects, setSubjects] = useState(null);
  const [selected, setSelected] = useState(null);
  const [loadError, setLoadError] = useState(false);
  const [message, setMessage] = useState(null); // {text, error}
  const [progress, setProgress] = useState(null); // {done, all} while uploading

  const load = useCallback(() => getCurriculum()
    .then((data) => { setSubjects(data); setLoadError(false); })
    .catch(() => setLoadError(true)), []);
  useEffect(() => { load(); }, [load, language]);

  const open = async (key) => {
    setMessage(null);
    try { await openCurriculumFile(key); }
    catch { setMessage({ text: c.openError, error: true }); }
  };

  // `entries` is [[catalogue key, File]]; sent one by one, each is up to 10 MB.
  const upload = async (entries, skipped = []) => {
    setMessage(null);
    let done = 0;
    try {
      for (const [key, file] of entries) {
        setProgress({ done, all: entries.length });
        await uploadCurriculumFile(key, file);
        done += 1;
      }
      setMessage({
        text: [done > 0 && c.uploaded(done), skipped.length > 0 && c.skipped(skipped.join(', '))].filter(Boolean).join(' '),
        error: skipped.length > 0,
      });
    } catch (error) {
      setMessage({ text: `${entries[done][1].name}: ${error.message}`, error: true });
    } finally {
      setProgress(null);
      load();
    }
  };

  const uploadMany = (files) => {
    const known = fileKeys(subjects);
    const keyOf = (file) => file.name.replace(/\.pdf$/i, '');
    upload(files.filter((file) => known.has(keyOf(file))).map((file) => [keyOf(file), file]),
      files.filter((file) => !known.has(keyOf(file))).map((file) => file.name));
  };

  // Students can follow the link; staff have no development screen, so it is a plain label for them.
  const openModule = user.role !== 'student' ? null : (module) => {
    sessionStorage.setItem(`mindmetric-development:${user.id}:cluster`, String(module.cluster));
    goTo('development');
  };

  const subject = subjects && (subjects.find((item) => item.key === selected) || subjects[0]);

  return (
    <div className="mm-cur">
      <header className="cur-heading">
        <div>
          <span className="cur-eyebrow">{c.eyebrow}</span>
          <h1>{c.title}</h1>
          <p>{c.subtitle}</p>
        </div>
        <LanguageSwitcher />
      </header>

      {loadError && (
        <div className="cur-message is-error" role="alert">
          {c.loadError} <button type="button" className="cur-link" onClick={load}>{c.retry}</button>
        </div>
      )}
      {!subjects && !loadError && <p role="status">{c.loading}</p>}

      {subject && (
        <>
          {isAdmin && (
            <div className="cur-upload">
              <FileButton className="cur-button" multiple disabled={Boolean(progress)} onFiles={uploadMany}>{c.uploadAll}</FileButton>
              <small>{c.uploadHint}</small>
            </div>
          )}
          <div aria-live="polite">
            {progress && <p className="cur-message">{c.uploading(progress.done, progress.all)}</p>}
            {message && <p className={`cur-message${message.error ? ' is-error' : ''}`}>{message.text}</p>}
          </div>

          <div className="cur-subjects" role="group" aria-label={c.subjects}>
            {subjects.map((item) => {
              const lectures = allLectures(item);
              return (
                <button type="button" key={item.key} className="cur-subject" aria-pressed={item.key === subject.key} onClick={() => setSelected(item.key)}>
                  <span className="cur-approved">✓ {c.approved}</span>
                  <strong>{item.title}</strong>
                  <span>{item.code} · {item.year}</span>
                  <span>{c.coverage(readyCount(lectures), lectures.length)}</span>
                </button>
              );
            })}
          </div>

          <section className="cur-panel" aria-label={subject.title}>
            <h2>{subject.title}</h2>
            <dl className="cur-facts">
              <div><dt>{c.department}</dt><dd>{subject.department}</dd></div>
              <div><dt>{c.approval}</dt><dd>{subject.approval}</dd></div>
            </dl>
            <dl className="cur-stats">
              <div><dt>{c.credits}</dt><dd>{subject.credits}</dd></div>
              <div><dt>{c.total}</dt><dd>{subject.hours.total}</dd></div>
              <div><dt>{c.lectures}</dt><dd>{subject.hours.lectures}</dd></div>
              <div><dt>{c.practice}</dt><dd>{subject.hours.practice}</dd></div>
              <div><dt>{c.independent}</dt><dd>{subject.hours.independent}</dd></div>
            </dl>
            <div className="cur-documents">
              {subject.documents.map((document) => (document.size ? (
                <button type="button" key={document.key} className="cur-button" onClick={() => open(document.key)}>{c.document[document.language]}</button>
              ) : <span key={document.key} className="cur-missing">{c.document[document.language]}: {c.missing}</span>))}
            </div>
            {subject.translated && <p className="cur-note">{c.translated}</p>}
          </section>

          {subject.methods.length > 0 && (
            <section className="cur-panel">
              <h3>{c.methods}</h3>
              <p className="cur-note">{c.methodsNote}</p>
              <ul className="cur-methods">
                {subject.methods.map((method) => (
                  <li key={method.module.key}><span>{method.title}</span><ModuleLink c={c} module={method.module} onOpen={openModule} /></li>
                ))}
              </ul>
            </section>
          )}

          {subject.semesters.map((semester) => (
            <details key={`${subject.key}-${semester.number}`} className="cur-panel cur-semester" open={semester.number === 1}>
              <summary>
                <h3>{c.semester(semester.number)}</h3>
                <span>{c.coverage(readyCount(semester.lectures), semester.lectures.length)}</span>
              </summary>
              <ol>
                {semester.lectures.map((lecture) => (
                  <li key={lecture.number}>
                    <span className="cur-number" aria-hidden="true">{lecture.number}</span>
                    <div className="cur-topic">
                      <strong>{lecture.title}</strong>
                      {lecture.details && <p>{lecture.details}</p>}
                      {lecture.modules.map((module) => <ModuleLink key={module.key} c={c} module={module} onOpen={openModule} />)}
                    </div>
                    <span className="cur-hours">{c.hours(lecture.hours)}</span>
                    <div className="cur-file">
                      {lecture.file.size && (
                        <button type="button" className="cur-button is-secondary" aria-label={c.openLabel(lecture.title)} onClick={() => open(lecture.file.key)}>{c.open} (PDF)</button>
                      )}
                      {!lecture.file.size && !isAdmin && <span className="cur-missing">{c.missing}</span>}
                      {!lecture.file.size && isAdmin && (
                        <FileButton className="cur-button is-secondary" disabled={Boolean(progress)} label={c.uploadLabel(lecture.title)}
                          onFiles={(files) => upload([[lecture.file.key, files[0]]])}>{c.upload}</FileButton>
                      )}
                    </div>
                  </li>
                ))}
              </ol>
            </details>
          ))}
        </>
      )}
    </div>
  );
}

function ModuleLink({ c, module, onOpen }) {
  const text = `${c.module}: ${module.title}${module.partial ? ` (${c.partial})` : ''}`;
  if (!onOpen) return <span className="cur-module">{text}</span>;
  return <button type="button" className="cur-module" onClick={() => onOpen(module)}>{text} →</button>;
}

/** A file picker that looks like a button and stays reachable from the keyboard. */
function FileButton({ children, className, label, multiple = false, disabled, onFiles }) {
  return (
    <label className={className} data-disabled={disabled || undefined}>
      {children}
      <input
        type="file" accept="application/pdf,.pdf" multiple={multiple} disabled={disabled} aria-label={label}
        onChange={(event) => {
          const files = [...event.target.files];
          event.target.value = ''; // so the same file can be picked again
          if (files.length) onFiles(files);
        }}
      />
    </label>
  );
}

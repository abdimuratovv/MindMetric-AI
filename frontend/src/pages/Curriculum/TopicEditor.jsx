import { useState } from 'react';

import { createTopic, deleteTopic, updateTopic } from '../../api/curriculum.js';

const EMPTY = { title_uz: '', title_ru: '', hours: '', module_key: '' };

/**
 * The independent-work topics of one subject. This list is what students see
 * under the modules; teachers maintain it, admins only read it (`canEdit`).
 */
export default function TopicEditor({ subject, modules, language, c, canEdit, onChanged }) {
  const [editing, setEditing] = useState(null); // {id, semester} or {id: 'new', semester}
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  const moduleTitle = (key) => modules.find((module) => module.key === key)?.title || key;
  const run = async (action) => {
    setBusy(true);
    setError('');
    try {
      await action();
      await onChanged();
      setEditing(null);
    } catch (err) { setError(err.message); } finally { setBusy(false); }
  };
  const open = (id, semester) => { setError(''); setEditing({ id, semester }); };
  const save = (topic, values) => run(() => (topic ? updateTopic(topic.id, values) : createTopic({ ...values, subject: subject.key })));
  const remove = (topic) => {
    if (window.confirm(c.confirmDelete(topic.title_uz))) run(() => deleteTopic(topic.id));
  };
  const form = (topic, semester) => (
    <TopicForm key={topic?.id ?? `new-${semester}`} initial={topic || { ...EMPTY, semester }} semesters={subject.semesters} modules={modules}
      c={c} busy={busy} error={error} onCancel={() => setEditing(null)} onSave={(values) => save(topic, values)} />
  );

  return (
    <section className="cur-panel" aria-labelledby="cur-topics-heading">
      <h3 id="cur-topics-heading">{c.topics}</h3>
      <p className="cur-note">{canEdit ? c.topicsNoteTeacher : c.topicsNote}</p>
      {error && !editing && <p className="cur-message is-error" role="alert">{error}</p>}
      {subject.semesters.map(({ number, independent_topics: topics }) => (
        <details key={`${subject.key}-${number}`} className="cur-semester cur-topics" open={number === 1}>
          <summary>
            <strong>{c.semester(number)}</strong>
            <span>{c.topicsTotal(topics.length, topics.reduce((sum, topic) => sum + topic.hours, 0))}</span>
          </summary>
          <ol>
            {topics.map((topic, index) => (editing?.id === topic.id ? <li key={topic.id} className="is-editing">{form(topic, number)}</li> : (
              <li key={topic.id}>
                <span className="cur-number" aria-hidden="true">{index + 1}</span>
                <div className="cur-topic">
                  <strong>{(language === 'ru' && topic.title_ru) || topic.title_uz}</strong>
                  {topic.module_key && <span className="cur-module">{c.module}: {moduleTitle(topic.module_key)}</span>}
                </div>
                <span className="cur-hours">{c.hours(topic.hours)}</span>
                {canEdit && (
                  <div className="cur-file">
                    <button type="button" className="cur-link" disabled={busy} aria-label={`${c.edit}: ${topic.title_uz}`} onClick={() => open(topic.id, number)}>{c.edit}</button>
                    <button type="button" className="cur-link is-danger" disabled={busy} aria-label={`${c.remove}: ${topic.title_uz}`} onClick={() => remove(topic)}>{c.remove}</button>
                  </div>
                )}
              </li>
            )))}
          </ol>
          {canEdit && (editing?.id === 'new' && editing.semester === number ? form(null, number) : (
            <button type="button" className="cur-button is-secondary" disabled={busy} onClick={() => open('new', number)}>+ {c.addTopic}</button>
          ))}
        </details>
      ))}
    </section>
  );
}

function TopicForm({ initial, semesters, modules, c, busy, error, onCancel, onSave }) {
  const [values, setValues] = useState({
    title_uz: initial.title_uz, title_ru: initial.title_ru, semester: initial.semester, hours: initial.hours, module_key: initial.module_key,
  });
  const field = (name) => ({ value: values[name], disabled: busy, onChange: (event) => setValues({ ...values, [name]: event.target.value }) });
  // A module withdrawn after it was chosen stays selectable, so saving does not silently drop the link.
  const missing = values.module_key && !modules.some((module) => module.key === values.module_key);

  return (
    <form className="cur-form" onSubmit={(event) => {
      event.preventDefault();
      onSave({ ...values, semester: Number(values.semester), hours: Number(values.hours) });
    }}>
      <label className="is-wide">{c.titleUz}<input autoFocus required maxLength={300} {...field('title_uz')} /></label>
      <label className="is-wide">{c.titleRu}<input maxLength={300} {...field('title_ru')} /></label>
      <label>{c.semesterLabel}<select {...field('semester')}>{semesters.map(({ number }) => <option key={number} value={number}>{number}</option>)}</select></label>
      <label>{c.hoursLabel}<input required type="number" min={1} max={200} {...field('hours')} /></label>
      <label>{c.moduleLabel}
        <select {...field('module_key')}>
          <option value="">{c.noModule}</option>
          {missing && <option value={values.module_key}>{values.module_key}</option>}
          {modules.map((module) => <option key={module.key} value={module.key}>{module.title}</option>)}
        </select>
      </label>
      {error && <p className="cur-message is-error is-wide" role="alert">{error}</p>}
      <div className="cur-form-actions is-wide">
        <button type="submit" className="cur-button" disabled={busy}>{busy ? c.saving : c.save}</button>
        <button type="button" className="cur-button is-secondary" disabled={busy} onClick={onCancel}>{c.cancel}</button>
      </div>
    </form>
  );
}

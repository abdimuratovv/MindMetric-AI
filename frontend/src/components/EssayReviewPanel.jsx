import { useEffect, useState } from 'react';

import { correctEssayScores, getStudentEssays, resetEssayScores } from '../api/teacher.js';
import { useLanguage } from '../i18n/LanguageContext.jsx';

const BADGE = { fontSize: '10.5px', fontWeight: 700, padding: '3px 9px', borderRadius: '100px', whiteSpace: 'nowrap' };
const CELL = { padding: '7px 8px', fontSize: '12.5px', borderBottom: '1px solid rgba(31,55,75,0.07)' };

/**
 * Teacher check of the automatically graded essay answers: the automatic rubric
 * scores stay visible next to the teacher's, and saving or withdrawing a
 * correction recomputes the student's scores server-side
 * (apps.scoring.essay_review). `onScoresChanged` lets the parent refetch the
 * indicator chips and headline score.
 */
export default function EssayReviewPanel({ studentId, onScoresChanged }) {
  const { t, language } = useLanguage();
  const [data, setData] = useState(null);

  useEffect(() => {
    setData(null);
    getStudentEssays(studentId).then(setData);
  }, [studentId, language]);

  if (!data) return null;

  const applyResult = (payload) => {
    setData(payload);
    onScoresChanged?.();
  };

  return (
    <div style={{ marginBottom: '24px' }}>
      <h3 style={{ fontSize: '14px', fontWeight: 700, color: '#161F24', margin: '0 0 4px' }}>{t('teacherReview.essays.title')}</h3>
      <p style={{ fontSize: '12px', color: '#556269', margin: '0 0 6px' }}>{t('teacherReview.essays.subtitle')}</p>
      {data.essays.length > 0 && (
        <p style={{ fontSize: '12px', fontWeight: 700, color: '#2E5570', margin: '0 0 12px' }}>
          {t('teacherReview.essays.indicatorNow')(data.indicatorLabel, data.indicatorScore)}
        </p>
      )}
      {data.essays.length === 0 ? (
        <p style={{ fontSize: '12.5px', color: '#939EA3', fontStyle: 'italic', margin: 0 }}>{t('teacherReview.essays.empty')}</p>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
          {data.essays.map((essay) => (
            <EssayCard
              key={essay.id}
              essay={essay}
              criteria={data.criteria}
              maxTotal={data.maxTotal}
              studentId={studentId}
              onSaved={applyResult}
            />
          ))}
        </div>
      )}
    </div>
  );
}

function EssayCard({ essay, criteria, maxTotal, studentId, onSaved }) {
  const { t, language } = useLanguage();
  const corrected = essay.teacherScores != null;
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState({});
  const [comment, setComment] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [savedNote, setSavedNote] = useState(false);

  const startEditing = () => {
    setDraft({ ...(essay.teacherScores ?? essay.autoScores) });
    setComment(essay.teacherComment || '');
    setError('');
    setEditing(true);
  };

  const run = async (request) => {
    setBusy(true);
    setError('');
    try {
      const payload = await request();
      setEditing(false);
      setSavedNote(true);
      onSaved(payload);
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  };

  const draftComplete = criteria.every((c) => Number.isInteger(draft[c.key]));
  const draftTotal = criteria.reduce((sum, c) => sum + (draft[c.key] ?? 0), 0);
  const reviewedDate = essay.reviewedAt
    ? new Date(essay.reviewedAt).toLocaleDateString(language === 'ru' ? 'ru-RU' : 'uz-UZ')
    : '';

  return (
    <div style={{
      borderRadius: '14px', padding: '14px 16px', background: 'rgba(255,255,255,0.7)',
      border: `1px solid ${corrected ? 'rgba(31,75,57,0.25)' : 'rgba(31,55,75,0.1)'}`,
      opacity: essay.isCurrentRun ? 1 : 0.75,
    }}>
      <div style={{ display: 'flex', gap: '6px', flexWrap: 'wrap', alignItems: 'center', marginBottom: '8px' }}>
        <span style={{ ...BADGE, ...(corrected ? { background: '#DCEFE2', color: '#1F4B39' } : { background: '#EAF2F5', color: '#2E5570' }) }}>
          {corrected ? t('teacherReview.essays.teacherBadge') : t('teacherReview.essays.autoBadge')}
        </span>
        {!essay.isCurrentRun && (
          <span style={{ ...BADGE, background: '#F3F0E6', color: '#6B5B2E' }}>{t('teacherReview.essays.olderRun')}</span>
        )}
        <span style={{ marginLeft: 'auto', fontSize: '15px', fontWeight: 700, color: '#1F374B' }}>
          {corrected && <span style={{ fontSize: '12px', color: '#939EA3', textDecoration: 'line-through', marginRight: '6px' }}>{essay.autoTotal}</span>}
          {essay.total}/{maxTotal}
        </span>
      </div>

      <div style={{ fontSize: '11px', fontWeight: 700, color: '#939EA3', textTransform: 'uppercase', letterSpacing: '0.04em' }}>{t('teacherReview.essays.question')}</div>
      <p style={{ fontSize: '12.5px', color: '#3B444A', margin: '2px 0 10px' }}>{essay.prompt}</p>

      <div style={{ fontSize: '11px', fontWeight: 700, color: '#939EA3', textTransform: 'uppercase', letterSpacing: '0.04em' }}>{t('teacherReview.essays.answer')}</div>
      <div style={{
        fontSize: '13px', color: '#161F24', margin: '2px 0 12px', padding: '10px 12px', borderRadius: '10px',
        background: '#F7F9FA', maxHeight: '180px', overflowY: 'auto', whiteSpace: 'pre-wrap', lineHeight: 1.5,
      }}>{essay.text || '—'}</div>

      <table style={{ width: '100%', borderCollapse: 'collapse', marginBottom: '10px' }}>
        <thead>
          <tr style={{ color: '#939EA3', fontSize: '11px', textAlign: 'left' }}>
            <th style={{ ...CELL, fontSize: '11px' }}>{t('teacherReview.essays.criterion')}</th>
            <th style={{ ...CELL, fontSize: '11px', textAlign: 'center', width: '60px' }}>{t('teacherReview.essays.auto')}</th>
            <th style={{ ...CELL, fontSize: '11px', textAlign: editing ? 'left' : 'center', width: editing ? '130px' : '90px' }}>{t('teacherReview.essays.teacher')}</th>
          </tr>
        </thead>
        <tbody>
          {criteria.map((c) => (
            <tr key={c.key}>
              <td style={{ ...CELL, color: '#3B444A', fontWeight: 600 }}>{c.label} <span style={{ color: '#939EA3', fontWeight: 400 }}>(0–{c.maxPoints})</span></td>
              <td style={{ ...CELL, textAlign: 'center', color: '#556269' }}>{essay.autoScores[c.key] ?? '—'}</td>
              <td style={{ ...CELL, textAlign: editing ? 'left' : 'center' }}>
                {editing ? (
                  <div style={{ display: 'flex', gap: '3px', flexWrap: 'wrap' }}>
                    {Array.from({ length: c.maxPoints + 1 }, (_, v) => (
                      <button key={v} type="button" className="mm-btn" onClick={() => setDraft((d) => ({ ...d, [c.key]: v }))} style={{
                        width: '25px', padding: '5px 0', borderRadius: '7px', cursor: 'pointer', fontSize: '12px', fontWeight: 700,
                        border: `1px solid ${draft[c.key] === v ? '#2E5570' : 'rgba(31,55,75,0.14)'}`,
                        background: draft[c.key] === v ? '#2E5570' : 'rgba(255,255,255,0.6)',
                        color: draft[c.key] === v ? '#fff' : '#556269',
                      }}>{v}</button>
                    ))}
                  </div>
                ) : (
                  <span style={{ fontWeight: 700, color: corrected ? '#1F4B39' : '#C3CACC' }}>{corrected ? essay.teacherScores[c.key] : '—'}</span>
                )}
              </td>
            </tr>
          ))}
          {editing && (
            <tr>
              <td style={{ ...CELL, fontWeight: 700, color: '#161F24', borderBottom: 'none' }}>{t('teacherReview.essays.total')}</td>
              <td style={{ ...CELL, textAlign: 'center', borderBottom: 'none' }}>{essay.autoTotal}</td>
              <td style={{ ...CELL, fontWeight: 700, color: '#2E5570', borderBottom: 'none' }}>{draftTotal}/{maxTotal}</td>
            </tr>
          )}
        </tbody>
      </table>

      {!editing && corrected && (
        <div style={{ fontSize: '11.5px', color: '#556269', marginBottom: '10px' }}>
          {essay.reviewedBy && <div>{t('teacherReview.essays.reviewedBy')(essay.reviewedBy, reviewedDate)}</div>}
          {essay.teacherComment && <div style={{ fontStyle: 'italic', marginTop: '2px' }}>«{essay.teacherComment}»</div>}
        </div>
      )}

      {editing && (
        <textarea
          value={comment}
          onChange={(e) => setComment(e.target.value)}
          placeholder={t('teacherReview.essays.commentPlaceholder')}
          style={{
            width: '100%', minHeight: '56px', padding: '9px 11px', borderRadius: '10px', border: '1px solid rgba(31,55,75,0.14)',
            fontFamily: 'Manrope', fontSize: '12.5px', outline: 'none', background: 'rgba(255,255,255,0.8)', resize: 'vertical', marginBottom: '10px',
          }}
        />
      )}

      {error && <div style={{ fontSize: '12px', color: '#A33A3A', marginBottom: '8px' }}>{error}</div>}
      {savedNote && !editing && !error && (
        <div style={{ fontSize: '12px', color: '#1F4B39', fontWeight: 700, marginBottom: '8px' }}>✓ {t('teacherReview.essays.saved')}</div>
      )}

      <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
        {editing ? (
          <>
            <button type="button" className="mm-btn" disabled={busy || !draftComplete}
              onClick={() => run(() => correctEssayScores(studentId, essay.id, draft, comment))}
              style={{ ...pill, background: '#2E5570', color: '#fff', border: 'none', opacity: draftComplete ? 1 : 0.5 }}>
              {busy && <span className="mm-spinner" />}{t('teacherReview.essays.save')}
            </button>
            <button type="button" className="mm-btn" disabled={busy} onClick={() => setEditing(false)} style={pill}>
              {t('teacherReview.essays.cancel')}
            </button>
          </>
        ) : (
          <>
            <button type="button" className="mm-btn" onClick={startEditing} style={pill}>{t('teacherReview.essays.edit')}</button>
            {corrected && (
              <button type="button" className="mm-btn" disabled={busy}
                onClick={() => run(() => resetEssayScores(studentId, essay.id))} style={pill}>
                {busy && <span className="mm-spinner" />}{t('teacherReview.essays.reset')}
              </button>
            )}
          </>
        )}
      </div>
    </div>
  );
}

const pill = {
  display: 'flex', alignItems: 'center', gap: '6px', padding: '7px 14px', borderRadius: '100px', cursor: 'pointer',
  fontSize: '12px', fontWeight: 700, border: '1px solid rgba(31,55,75,0.18)', background: 'rgba(255,255,255,0.7)', color: '#2E5570',
};

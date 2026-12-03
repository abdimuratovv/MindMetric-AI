import { useEffect, useState } from 'react';

import { createTeacher, deleteTeacher, getTeachers } from '../../api/admin.js';
import PasswordVisibilityToggle from '../../components/PasswordVisibilityToggle.jsx';
import { useLanguage } from '../../i18n/LanguageContext.jsx';

const INPUT_STYLE = {
  width: '100%', boxSizing: 'border-box', padding: '11px 14px', borderRadius: '10px', border: '1px solid rgba(31,55,75,0.14)',
  fontSize: '14px', fontFamily: 'Manrope', outline: 'none', background: 'rgba(255,255,255,0.85)', color: '#161F24',
};
const LABEL_STYLE = { display: 'block', fontSize: '12.5px', fontWeight: 700, color: '#556269', marginBottom: '6px' };
const CARD_STYLE = {
  padding: '24px 26px', borderRadius: '20px', background: 'rgba(255,255,255,0.6)',
  border: '1px solid rgba(255,255,255,0.85)', backdropFilter: 'blur(14px)',
};
const H2_STYLE = { fontFamily: "'Montserrat',sans-serif", fontWeight: 700, fontSize: '18px', color: '#161F24', margin: '0 0 16px' };
const EMPTY_FORM = { firstName: '', lastName: '', email: '', password: '' };

/** Admin-only: provision teacher accounts and remove them. */
export default function Teachers() {
  const { t } = useLanguage();
  const [teachers, setTeachers] = useState([]);
  const [loadError, setLoadError] = useState(false);
  const [form, setForm] = useState(EMPTY_FORM);
  const [showPassword, setShowPassword] = useState(false);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState(null); // {text, error}
  const [removingId, setRemovingId] = useState(null);

  useEffect(() => {
    getTeachers().then(setTeachers).catch(() => setLoadError(true));
  }, []);

  const update = (key, value) => { setForm((f) => ({ ...f, [key]: value })); setMessage(null); };

  const submit = async (e) => {
    e.preventDefault();
    setSaving(true);
    try {
      const teacher = await createTeacher(form);
      setTeachers((list) => [...list, teacher].sort((a, b) => a.name.localeCompare(b.name)));
      setForm(EMPTY_FORM);
      setShowPassword(false);
      setMessage({ text: t('teachers.created'), error: false });
    } catch (err) {
      setMessage({ text: err.message, error: true });
    } finally {
      setSaving(false);
    }
  };

  const remove = async (teacher) => {
    if (!window.confirm(t('teachers.confirmRemove')(teacher.name))) return;
    setRemovingId(teacher.id);
    try {
      await deleteTeacher(teacher.id);
      setTeachers((list) => list.filter((x) => x.id !== teacher.id));
    } catch (err) {
      setMessage({ text: err.message, error: true });
    } finally {
      setRemovingId(null);
    }
  };

  // dd.mm.yyyy for both languages — browsers render uz-UZ month names inconsistently.
  const formatDate = (iso) => new Date(iso).toLocaleDateString('ru-RU', { day: '2-digit', month: '2-digit', year: 'numeric' });

  const field = (key, label, props = {}) => (
    <div style={{ flex: '1 1 220px', minWidth: 0 }}>
      <label htmlFor={`teacher-${key}`} style={LABEL_STYLE}>{label}</label>
      <input id={`teacher-${key}`} value={form[key]} onChange={(e) => update(key, e.target.value)} style={INPUT_STYLE} {...props} />
    </div>
  );

  return (
    <div style={{ animation: 'mm-fade-up 0.4s ease both', maxWidth: '760px' }}>
      <h1 style={{ fontFamily: "'Montserrat',sans-serif", fontWeight: 700, fontSize: '30px', color: '#161F24', margin: '0 0 6px' }}>{t('teachers.title')}</h1>
      <p style={{ fontSize: '14px', color: '#556269', margin: '0 0 24px', lineHeight: 1.5 }}>{t('teachers.subtitle')}</p>

      <form onSubmit={submit} style={{ ...CARD_STYLE, display: 'flex', flexDirection: 'column', gap: '16px', marginBottom: '20px' }}>
        <h2 style={{ ...H2_STYLE, margin: 0 }}>{t('teachers.addTitle')}</h2>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '16px' }}>
          {field('firstName', t('teachers.firstName'), { maxLength: 150, autoComplete: 'off' })}
          {field('lastName', t('teachers.lastName'), { maxLength: 150, autoComplete: 'off' })}
        </div>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '16px' }}>
          {field('email', t('teachers.email'), { type: 'email', autoComplete: 'off' })}
          <div style={{ flex: '1 1 220px', minWidth: 0 }}>
            <label htmlFor="teacher-password" style={LABEL_STYLE}>{t('teachers.password')}</label>
            <div style={{ position: 'relative' }}>
              <input
                id="teacher-password" type={showPassword ? 'text' : 'password'} autoComplete="new-password"
                value={form.password} onChange={(e) => update('password', e.target.value)}
                style={{ ...INPUT_STYLE, paddingRight: '42px' }}
              />
              <PasswordVisibilityToggle
                visible={showPassword} onToggle={() => setShowPassword((v) => !v)}
                label={showPassword ? t('teachers.hidePassword') : t('teachers.showPassword')}
              />
            </div>
            <div style={{ fontSize: '11.5px', color: '#939EA3', marginTop: '5px' }}>{t('teachers.passwordHint')}</div>
          </div>
        </div>
        <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: '14px' }}>
          <button type="submit" disabled={saving} style={{ padding: '10px 22px', borderRadius: '10px', border: 'none', background: '#1F374B', color: '#fff', fontFamily: 'Manrope', fontWeight: 700, fontSize: '13.5px', cursor: saving ? 'default' : 'pointer', opacity: saving ? 0.6 : 1 }}>
            {t('teachers.add')}
          </button>
          {message && <span role="status" style={{ fontSize: '13px', fontWeight: 600, color: message.error ? '#BD5B4C' : '#2E7052' }}>{message.text}</span>}
        </div>
      </form>

      <div style={CARD_STYLE}>
        <h2 style={H2_STYLE}>{t('teachers.listTitle')}</h2>
        {loadError && <p style={{ fontSize: '13px', color: '#BD5B4C', fontWeight: 600, margin: 0 }}>{t('teachers.loadError')}</p>}
        {!loadError && teachers.length === 0 && <p style={{ fontSize: '13.5px', color: '#939EA3', margin: 0 }}>{t('teachers.empty')}</p>}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
          {teachers.map((teacher) => (
            <div key={teacher.id} style={{ display: 'flex', alignItems: 'center', gap: '12px', padding: '12px 14px', borderRadius: '14px', background: 'rgba(255,255,255,0.55)', border: '1px solid rgba(31,55,75,0.08)' }}>
              <div style={{ width: '36px', height: '36px', flexShrink: 0, borderRadius: '50%', background: 'rgba(46,85,112,0.12)', color: '#1F374B', display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 700, fontSize: '13px' }}>
                {teacher.initials}
              </div>
              <div style={{ flex: 1, minWidth: 0 }}>
                <div style={{ fontSize: '14px', fontWeight: 700, color: '#161F24', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{teacher.name}</div>
                <div style={{ fontSize: '12px', color: '#556269', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{teacher.email}</div>
                <div style={{ fontSize: '11.5px', color: '#939EA3', marginTop: '2px' }}>
                  {t('teachers.lastLogin')}: {teacher.lastLogin ? formatDate(teacher.lastLogin) : t('teachers.never')}
                </div>
              </div>
              <button
                type="button" onClick={() => remove(teacher)} disabled={removingId === teacher.id}
                style={{ flexShrink: 0, padding: '7px 12px', borderRadius: '8px', border: '1px solid rgba(189,91,76,0.35)', background: 'transparent', color: '#BD5B4C', fontFamily: 'Manrope', fontWeight: 700, fontSize: '12.5px', cursor: 'pointer', opacity: removingId === teacher.id ? 0.6 : 1 }}
              >
                {t('teachers.remove')}
              </button>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

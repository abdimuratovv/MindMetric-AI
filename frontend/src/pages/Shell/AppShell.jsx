import { useEffect, useState } from 'react';

import logoIcon from '../../assets/logo-icon.png';
import { getActiveCall, joinCall } from '../../api/videocalls.js';
import { useLanguage } from '../../i18n/LanguageContext.jsx';
import { useSupportUnread } from '../../state/useSupportPolling.js';
import Achievements from './Achievements.jsx';
import AdminOverview from './AdminOverview.jsx';
import AdminStudentDetail from './AdminStudentDetail.jsx';
import Analytics from './Analytics.jsx';
import AdminSettings from './AdminSettings.jsx';
import Profile from './Profile.jsx';
import Students from './Students.jsx';
import QuestionBank from './QuestionBank.jsx';
import Results from './Results.jsx';
import DevelopmentPage from '../Development/DevelopmentPage.jsx';
import CurriculumPage from '../Curriculum/CurriculumPage.jsx';
import { getDevelopmentCapabilities } from '../../api/development.js';
import StudentSelection from './StudentSelection.jsx';
import SupportInbox from './SupportInbox.jsx';
import SupportStudent from './SupportStudent.jsx';
import TeacherReview from './TeacherReview.jsx';
import Teachers from './Teachers.jsx';

// No WebSockets in this stack, so an incoming call is detected by short
// polling instead of a push notification — see apps.videocalls.views.ActiveCallView.
const CALL_POLL_INTERVAL_MS = 8000;

// The one nav entry per role that the support badge belongs on.
const SUPPORT_SCREENS = ['support', 'supportInbox'];

// Every role's own profile settings — the last entry in each menu.
const PROFILE_NAV = { key: 'profile', labelKey: 'profile', iconPath: 'M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2M12 11a4 4 0 100-8 4 4 0 000 8z' };

// Ported from `navConfigs` in renderVals() (lines 827-839). `labelKey` looks
// up the translated label at render time (see i18n/translations.js `nav`).
// Teachers share the admin's student-facing screens (dashboard, roster, expert
// review, support inbox, question bank, test settings); teacher management and
// the institution name/term stay admin-only — the backend enforces the same split (IsStaffMember/IsAdmin).
const OVERVIEW_NAV = { key: 'admin', labelKey: 'overview', iconPath: 'M12 3l7 3v6c0 5-3.5 8-7 9-3.5-1-7-4-7-9V6z' };
const STUDENTS_NAV = { key: 'adminStudents', labelKey: 'students', iconPath: 'M16 21v-2a4 4 0 00-4-4H6a4 4 0 00-4 4v2M9 11a4 4 0 100-8 4 4 0 000 8zM22 21v-2a4 4 0 00-3-3.87M16 3.13a4 4 0 010 7.75' };
const REVIEW_NAV = { key: 'teacherReview', labelKey: 'reviewQueue', iconPath: 'M17 21v-2a4 4 0 00-3-3.87M9 11a4 4 0 100-8 4 4 0 000 8zM3 21v-2a4 4 0 013-3.87M16 3.13a4 4 0 010 7.75' };
const SUPPORT_INBOX_NAV = { key: 'supportInbox', labelKey: 'supportInbox', iconPath: 'M21 11.5a8.4 8.4 0 01-.9 3.8 8.5 8.5 0 01-7.6 4.7 8.4 8.4 0 01-3.8-.9L3 21l1.9-5.7a8.4 8.4 0 01-.9-3.8 8.5 8.5 0 014.7-7.6 8.4 8.4 0 013.8-.9h.5a8.5 8.5 0 018 8v.5z' };
// Approved university syllabi. Staff only: students see just the topics, inside the development page.
const CURRICULUM_NAV = { key: 'curriculum', labelKey: 'curriculum', iconPath: 'M2 4h7a3 3 0 013 3v13a2 2 0 00-2-2H2zM22 4h-7a3 3 0 00-3 3v13a2 2 0 012-2h8z' };
const QUESTION_BANK_NAV = { key: 'questionBank', labelKey: 'questionBank', iconPath: 'M9 4h6a1 1 0 011 1v1h1a2 2 0 012 2v11a2 2 0 01-2 2H7a2 2 0 01-2-2V8a2 2 0 012-2h1V5a1 1 0 011-1zM8 12h8M8 16h5' };
const SETTINGS_NAV = { key: 'adminSettings', labelKey: 'settings', iconPath: 'M12 15a3 3 0 100-6 3 3 0 000 6zM19.4 15a1.7 1.7 0 00.3 1.8l.1.1a2 2 0 11-2.8 2.8l-.1-.1a1.7 1.7 0 00-1.8-.3 1.7 1.7 0 00-1 1.5V21a2 2 0 11-4 0v-.1a1.7 1.7 0 00-1.1-1.5 1.7 1.7 0 00-1.8.3l-.1.1a2 2 0 11-2.8-2.8l.1-.1a1.7 1.7 0 00.3-1.8 1.7 1.7 0 00-1.5-1H3a2 2 0 110-4h.1a1.7 1.7 0 001.5-1.1 1.7 1.7 0 00-.3-1.8l-.1-.1a2 2 0 112.8-2.8l.1.1a1.7 1.7 0 001.8.3H9a1.7 1.7 0 001-1.5V3a2 2 0 114 0v.1a1.7 1.7 0 001 1.5 1.7 1.7 0 001.8-.3l.1-.1a2 2 0 112.8 2.8l-.1.1a1.7 1.7 0 00-.3 1.8V9a1.7 1.7 0 001.5 1H21a2 2 0 110 4h-.1a1.7 1.7 0 00-1.5 1z' };
const ADMIN_ONLY_SCREENS = ['teachers'];

const NAV_CONFIGS = {
  student: [
    { key: 'development', labelKey: 'development', iconPath: 'M12 3v18M3 12h18M5 6l4 3M15 15l4 3M5 18l4-3M15 9l4-3' },
    { key: 'selection', labelKey: 'assessments', iconPath: 'M3 3h8v8H3zM13 3h8v5h-8zM13 12h8v9h-8zM3 15h8v6H3z' },
    { key: 'results', labelKey: 'myResults', iconPath: 'M9 5h6a2 2 0 012 2v12a2 2 0 01-2 2H9a2 2 0 01-2-2V7a2 2 0 012-2zM9 3h6v4H9zM8 12l2 2 4-4' },
    { key: 'achievements', labelKey: 'achievements', iconPath: 'M12 2l2.4 5.8L20 9l-4.5 4 1.3 6-4.8-3-4.8 3 1.3-6L4 9l5.6-1.2z' },
    { key: 'support', labelKey: 'support', iconPath: 'M21 11.5a8.4 8.4 0 01-.9 3.8 8.5 8.5 0 01-7.6 4.7 8.4 8.4 0 01-3.8-.9L3 21l1.9-5.7a8.4 8.4 0 01-.9-3.8 8.5 8.5 0 014.7-7.6 8.4 8.4 0 013.8-.9h.5a8.5 8.5 0 018 8v.5z' },
    PROFILE_NAV,
  ],
  teacher: [OVERVIEW_NAV, STUDENTS_NAV, REVIEW_NAV, CURRICULUM_NAV, SUPPORT_INBOX_NAV, QUESTION_BANK_NAV, SETTINGS_NAV, PROFILE_NAV],
  admin: [
    OVERVIEW_NAV,
    STUDENTS_NAV,
    { key: 'teachers', labelKey: 'teachers', iconPath: 'M12 3L2 8l10 5 10-5-10-5zM6 10.5V16c0 1.7 2.7 3 6 3s6-1.3 6-3v-5.5M22 8v6' },
    REVIEW_NAV,
    CURRICULUM_NAV,
    SUPPORT_INBOX_NAV,
    QUESTION_BANK_NAV,
    SETTINGS_NAV,
    PROFILE_NAV,
  ],
};

/**
 * Ported verbatim from MindMetric AI.dc.html lines 111-136 (`showShell`
 * sidebar) plus the content-area router (lines 138-514) that swaps in the
 * screen matching `screen`.
 */
export default function AppShell({ screen, goTo, openStudent, selectedStudentId, adminView, setAdminView, studentsView, setStudentsView, supportView, setSupportView, studentReturnScreen, user, updateUser, logout, enterCall }) {
  const { t } = useLanguage();
  const [navOpen, setNavOpen] = useState(false);
  const role = user?.role || 'student';
  const [developmentAvailable, setDevelopmentAvailable] = useState(false);
  useEffect(() => {
    let cancelled = false;
    if (role !== 'student') { setDevelopmentAvailable(false); return undefined; }
    getDevelopmentCapabilities().then((data) => {
      if (!cancelled) setDevelopmentAvailable(data.available);
    }).catch(() => { if (!cancelled) setDevelopmentAvailable(false); });
    return () => { cancelled = true; };
  }, [role, user?.id]);
  // A student's report is a sub-page of wherever it was opened from, so that menu entry stays highlighted.
  const activeKey = screen === 'adminStudent' ? studentReturnScreen : screen;
  // Unread support replies, polled shell-wide (there are no WebSockets here -
  // see state/useSupportPolling). Passing `screen` refreshes the count the
  // moment the user navigates, so opening the thread clears the badge at once.
  const supportUnread = useSupportUnread(screen);

  const navItems = (NAV_CONFIGS[role] || NAV_CONFIGS.student).filter((n) => n.key !== 'development' || developmentAvailable).map((n) => ({
    ...n,
    label: t(`nav.${n.labelKey}`),
    bg: activeKey === n.key ? 'rgba(46,85,112,0.12)' : 'transparent',
    color: activeKey === n.key ? '#1F374B' : '#556269',
    badge: SUPPORT_SCREENS.includes(n.key) ? supportUnread : 0,
  }));

  // On mobile the sidebar is an off-canvas drawer (see .mm-shell-sidebar in
  // index.html); navigating or tapping the backdrop closes it again so it
  // doesn't stay open over the next screen.
  const closeNav = () => setNavOpen(false);
  const handleNav = (key) => { goTo(key); closeNav(); };
  const handleLogout = () => { closeNav(); logout(); };

  const [incomingCall, setIncomingCall] = useState(null);
  const [dismissedCallId, setDismissedCallId] = useState(null);
  const [joining, setJoining] = useState(false);

  useEffect(() => {
    if (role !== 'student') return undefined;
    let cancelled = false;
    const poll = () => getActiveCall().then((call) => { if (!cancelled) setIncomingCall(call); }).catch(() => {});
    poll();
    const interval = setInterval(poll, CALL_POLL_INTERVAL_MS);
    return () => { cancelled = true; clearInterval(interval); };
  }, [role]);

  const showBanner = incomingCall && incomingCall.callId !== dismissedCallId;

  const handleJoinCall = async () => {
    setJoining(true);
    try {
      const joined = await joinCall(incomingCall.callId);
      setIncomingCall(null);
      enterCall({ callId: joined.callId, roomName: joined.roomName, livekitUrl: joined.livekitUrl, token: joined.token });
    } finally {
      setJoining(false);
    }
  };

  const handleDismissCall = () => setDismissedCallId(incomingCall.callId);

  return (
    <div style={{ position: 'relative', zIndex: 1, minHeight: '100vh', display: 'flex' }}>
      {showBanner && (
        <div style={{
          position: 'fixed', top: '18px', left: '50%', transform: 'translateX(-50%)', zIndex: 60,
          display: 'flex', alignItems: 'center', gap: '14px', padding: '12px 16px 12px 18px', borderRadius: '16px',
          background: '#1F374B', color: '#fff', boxShadow: '0 12px 32px rgba(22,31,36,0.28)',
          fontFamily: 'Manrope', maxWidth: '92vw',
        }}>
          <div style={{ fontSize: '13px', fontWeight: 600 }}>{t('videoCall.incomingCallFrom')(incomingCall.initiatorName)}</div>
          <div style={{ display: 'flex', gap: '8px', flexShrink: 0 }}>
            <button className="mm-btn" disabled={joining} onClick={handleJoinCall} style={{
              padding: '7px 14px', borderRadius: '100px', border: 'none', cursor: 'pointer',
              background: '#3F9C6D', color: '#fff', fontWeight: 700, fontSize: '12.5px',
            }}>{t('videoCall.join')}</button>
            <button className="mm-btn" onClick={handleDismissCall} style={{
              padding: '7px 14px', borderRadius: '100px', border: 'none', cursor: 'pointer',
              background: 'rgba(255,255,255,0.14)', color: '#fff', fontWeight: 700, fontSize: '12.5px',
            }}>{t('videoCall.dismiss')}</button>
          </div>
        </div>
      )}
      {/* position:fixed (not a flex sibling in flow) so it can't fight the
          sidebar/content row for horizontal space once the sidebar becomes
          an off-canvas drawer on mobile — see .mm-shell-main's top padding
          below, which reserves clearance for this bar's height. */}
      <header className="mm-shell-topbar" style={{
        alignItems: 'center', justifyContent: 'space-between', padding: '14px 18px', gap: '12px',
        background: 'rgba(255,255,255,0.75)', borderBottom: '1px solid rgba(255,255,255,0.85)',
        backdropFilter: 'blur(16px)', position: 'fixed', top: 0, left: 0, right: 0, zIndex: 30,
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '9px', minWidth: 0 }}>
          <img src={logoIcon} alt="MindMetric AI" style={{ width: '26px', height: '26px', borderRadius: '7px', flexShrink: 0 }} />
          <span style={{ fontWeight: 800, fontSize: '14px', color: '#161F24', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>MindMetric AI</span>
        </div>
        <button
          className="mm-btn"
          onClick={() => setNavOpen(true)}
          aria-label={t('nav.menuToggle')}
          style={{
            border: 'none', background: 'rgba(46,85,112,0.1)', borderRadius: '10px', width: '38px', height: '38px',
            flexShrink: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', cursor: 'pointer', color: '#1F374B',
          }}>
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
            <path d="M4 7h16M4 12h16M4 17h16" />
          </svg>
        </button>
      </header>

      {navOpen && <div className="mm-shell-backdrop" onClick={closeNav} />}

      <aside className={`mm-shell-sidebar${navOpen ? ' mm-shell-sidebar-open' : ''}`} style={{
        width: '246px', flexShrink: 0, padding: '24px 16px', display: 'flex', flexDirection: 'column',
        background: 'rgba(255,255,255,0.5)', borderRight: '1px solid rgba(255,255,255,0.7)', backdropFilter: 'blur(18px)',
        // Pin the sidebar to the viewport instead of stretching to match the
        // main content column's height — otherwise on tall pages (long
        // student/admin screens) the flex row's default `align-items: stretch`
        // stretches the aside too, and the profile/logout footer (pushed to
        // the bottom via `nav`'s flex:1) ends up far below the fold.
        position: 'sticky', top: 0, height: '100vh', alignSelf: 'flex-start', overflowY: 'auto',
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '9px', padding: '8px 10px 22px' }}>
          <img src={logoIcon} alt="MindMetric AI" style={{ width: '28px', height: '28px', borderRadius: '8px' }} />
          <span style={{ fontWeight: 800, fontSize: '14.5px', color: '#161F24' }}>MindMetric AI</span>
        </div>
        <nav style={{ display: 'flex', flexDirection: 'column', gap: '3px', flex: 1 }}>
          {navItems.map((item) => (
            <button key={item.key} className="mm-btn" onClick={() => handleNav(item.key)} style={{
              display: 'flex', alignItems: 'center', gap: '11px', padding: '11px 14px', borderRadius: '12px',
              border: 'none', cursor: 'pointer', textAlign: 'left', background: item.bg, color: item.color,
              fontFamily: 'Manrope', fontWeight: 600, fontSize: '13.5px',
            }}>
              <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round">
                <path d={item.iconPath}></path>
              </svg>
              <span style={{ flex: 1, minWidth: 0 }}>{item.label}</span>
              {item.badge > 0 && (
                <span style={{
                  flexShrink: 0, minWidth: '18px', height: '18px', padding: '0 5px', borderRadius: '100px',
                  background: '#3F9C6D', color: '#fff', fontSize: '10.5px', fontWeight: 700,
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                }}>{item.badge > 9 ? '9+' : item.badge}</span>
              )}
            </button>
          ))}
        </nav>
        <div style={{
          display: 'flex', alignItems: 'center', gap: '10px', padding: '12px', borderRadius: '14px',
          background: 'rgba(255,255,255,0.6)', border: '1px solid rgba(255,255,255,0.8)',
        }}>
          {/* The name card is also a way into the profile settings. */}
          <button className="mm-btn" onClick={() => handleNav('profile')} title={t('nav.profile')} style={{
            flex: 1, minWidth: 0, display: 'flex', alignItems: 'center', gap: '10px', padding: 0,
            border: 'none', background: 'none', cursor: 'pointer', textAlign: 'left', fontFamily: 'Manrope',
          }}>
            <div style={{
              width: '34px', height: '34px', borderRadius: '50%', background: '#DCECEF', display: 'flex', flexShrink: 0,
              alignItems: 'center', justifyContent: 'center', fontWeight: 700, color: '#1F374B', fontSize: '13px',
            }}>{user?.initials}</div>
            <div style={{ flex: 1, minWidth: 0 }}>
              <div style={{ fontSize: '12.5px', fontWeight: 700, color: '#161F24', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                {user?.name}
              </div>
              <div style={{ fontSize: '11px', color: '#939EA3' }}>{t(`roles.${role}`)}</div>
            </div>
          </button>
          <button className="mm-btn" onClick={handleLogout} title={t('nav.logout')} style={{ border: 'none', background: 'none', cursor: 'pointer', color: '#939EA3', padding: '4px' }}>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round">
              <path d="M9 21H5a2 2 0 01-2-2V5a2 2 0 012-2h4M16 17l5-5-5-5M21 12H9"></path>
            </svg>
          </button>
        </div>
      </aside>

      <div className="mm-shell-main" style={{ flex: 1, minWidth: 0, padding: '32px 44px 60px', overflowX: 'hidden' }}>
        {screen === 'selection' && <StudentSelection user={user} goTo={goTo} />}
        {screen === 'results' && <Results user={user} goTo={goTo} developmentAvailable={developmentAvailable} />}
        {screen === 'development' && role === 'student' && <DevelopmentPage user={user} goTo={goTo} />}
        {screen === 'curriculum' && role !== 'student' && <CurriculumPage user={user} />}
        {screen === 'achievements' && <Achievements />}
        {screen === 'support' && <SupportStudent />}
        {screen === 'supportInbox' && <SupportInbox user={user} onOpenStudent={openStudent} view={supportView} setView={setSupportView} />}
        {screen === 'analytics' && <Analytics goTo={goTo} />}
        {screen === 'teacherReview' && <TeacherReview enterCall={enterCall} canApprove={role === 'teacher'} />}
        {screen === 'admin' && <AdminOverview onOpenStudent={openStudent} onViewAll={() => goTo('adminStudents')} view={adminView} setView={setAdminView} />}
        {screen === 'adminStudents' && <Students onOpenStudent={openStudent} view={studentsView} setView={setStudentsView} />}
        {screen === 'adminStudent' && <AdminStudentDetail studentId={selectedStudentId} onBack={() => goTo(studentReturnScreen)} />}
        {ADMIN_ONLY_SCREENS.includes(screen) && role !== 'admin' && <AdminOverview onOpenStudent={openStudent} onViewAll={() => goTo('adminStudents')} view={adminView} setView={setAdminView} />}
        {screen === 'questionBank' && role !== 'student' && <QuestionBank />}
        {screen === 'adminSettings' && role !== 'student' && <AdminSettings canEditInstitution={role === 'admin'} />}
        {screen === 'teachers' && role === 'admin' && <Teachers />}
        {screen === 'profile' && <Profile onUserUpdated={updateUser} />}
      </div>
    </div>
  );
}

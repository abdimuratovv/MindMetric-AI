import { api, buildQuery } from './client.js';

/** Review queue — {{ teacherStudents }}, searchable and filterable by faculty/course/group. */
export const getTeacherStudents = (search, filters = {}) =>
  api.get(`/teacher/students/${buildQuery({ search, ...filters })}`);

/** Selected student detail — {{ selectedStudent }}. */
export const getTeacherStudentDetail = (studentId) => api.get(`/teacher/students/${studentId}/`);

/** {{ submitReview }}. */
export const submitReview = (studentId, rubricScores, comment, approved = false) =>
  api.post(`/teacher/students/${studentId}/review/`, { rubric_scores: rubricScores, comment, approved });

export const approveReviews = (studentIds) =>
  api.post('/teacher/students/bulk-approve/', { student_ids: studentIds, approved: true });

/** Automatically graded essay answers, with any teacher correction alongside. */
export const getStudentEssays = (studentId) => api.get(`/teacher/students/${studentId}/essays/`);

/** Replace an essay's automatic rubric scores with the teacher's; scores are recomputed server-side. */
export const correctEssayScores = (studentId, responseId, rubricScores, comment) =>
  api.put(`/teacher/students/${studentId}/essays/${responseId}/`, { rubric_scores: rubricScores, comment });

/** Withdraw a correction — the automatic grade applies again. */
export const resetEssayScores = (studentId, responseId) =>
  api.delete(`/teacher/students/${studentId}/essays/${responseId}/`);

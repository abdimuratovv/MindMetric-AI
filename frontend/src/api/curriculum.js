import { api, downloadFile, fetchBlobUrl } from './client.js';

/** Staff only: {subjects, modules} — syllabi with lectures, files and independent-work topics, plus the open modules. */
export const getCurriculum = () => api.get('/curriculum/');

const filePath = (key) => `/curriculum/files/${key}/`;

/** Teacher only: a topic is {subject, semester, title_uz, title_ru, hours, module_key}. */
export const createTopic = (topic) => api.post('/curriculum/topics/', topic);
export const updateTopic = (id, changes) => api.patch(`/curriculum/topics/${id}/`, changes);
export const deleteTopic = (id) => api.delete(`/curriculum/topics/${id}/`);

/** Student only: the topics, each with its open module or the cluster it belongs to. */
export const getIndependentTopics = () => api.get('/curriculum/independent/');

/** Teacher only: create or replace the PDF behind a catalogue key. */
export function uploadCurriculumFile(key, file) {
  const form = new FormData();
  form.append('file', file, file.name);
  return api.putForm(filePath(key), form);
}

/**
 * Opens a stored PDF in a new tab. The tab is opened before the fetch, while
 * the click still counts as a user gesture; if the browser blocks it anyway,
 * the file is downloaded instead.
 */
export async function openCurriculumFile(key) {
  const tab = window.open('', '_blank');
  if (!tab) return downloadFile(filePath(key), `${key}.pdf`);
  try {
    const url = await fetchBlobUrl(filePath(key));
    tab.location.href = url;
    setTimeout(() => URL.revokeObjectURL(url), 60_000); // long enough for the viewer to load it
  } catch (error) {
    tab.close();
    throw error;
  }
  return undefined;
}
